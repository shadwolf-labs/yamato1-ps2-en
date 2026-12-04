#!/usr/bin/env python3
r"""
Movie subtitles (milestone 9), drawn by the game over each movie frame (decision 2: not re-encoded).

The movie player (Sony PsIIlibmpeg, FUN_00161f30, NOTES.md "Movie player") decodes each 640 x 480 frame and
builds a DMA packet that uploads it into one of two frame buffers (A: GS page 0, B: page 150; 640 wide, CT32);
the screen shows rows 16..463 of each (DISPFB DBY 16, 448 lines). Two hooks:

  SUB_INIT  replaces `jal 0x162d18` at 0x161F80 (movie start): frame counter 0, picks this movie's subtitle
            list by its number (DAT_005f8ef8, index in the path table at 0x5E8658).
  SUB_KICK  replaces `jal 0x161ef8` at 0x162248 (the DMA kick of a frame's packet, a0 = packet): counts the
            frame; if a subtitle is due, replaces the packet's END tag with a NEXT to our packet, which
            1. uploads our font (4-bit, 64 x up to 1024) and its 16 colours into rows of the same frame buffer the TV
               never shows (font: blocks 8-15 and 24-31 of pages 140..147, i.e. rows 464..479, columns 0..63 of
               a 128-wide texture; colours: block 0 = rows 0..7): the movie overwrites them every frame anyway,
               and nothing else in video memory is touched;
            2. sets up drawing into that frame buffer (context 1, all registers it uses are written: the movie
               player resets the GS at start and the game sets its own up again after the movie);
            3. draws one sprite per letter (white with a black outline, blended).
            No subtitle due: the END tag is put back.

Our code and data are an extra program block loaded just after the game's own data (at 0x605D00: the
start-up code's clearing loop overshoots its end, 0x605CC0, by 16 bytes); the heap
(newlib sbrk, start 0x605CC0 in the start-up code and at DAT_005ee3cc) starts after it instead. The heap's
highest end seen in any memory dump is 0x1DFB000 (during a movie), its limit 0x1F00000 (1 MB stack below
the top of memory), so the block's size comes off a margin of ~1 MB.

Subtitles: script/movies.json {"REM_00": [[start, end, "English"], ...]}, times in seconds (or "m:ss.s");
30 frames a second (all movies are 640 x 480, 30 fps). Lines wrap at WRAP pixels, at most 2 lines.

  python -X utf8 tools/moviesubs.py [--preview DIR]      (Pillow + numpy: no -I)
  from moviesubs import apply; apply(archives)           in tools/build.py
"""
import json
import os
import re
import struct
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "ps2"))
import mipsasm  # noqa: E402

SUBS = os.path.join(HERE, "..", "script", "movies.json")
TTF = os.path.join(HERE, "from_ps1", "fonts", "DejaVuSans-Bold.ttf")
ENABLED = os.environ.get("YM_MOVIESUBS") != "0"     # YM_MOVIESUBS=0 builds without movie subtitles

# movie numbers (index in the path table at 0x5E8658)
MOVIES = ["SCEN_OP", "SCEN_A", "SCEN_B", "SCEN_C", "SCEN_D", "SCEN_E", "SCEN_F", "REM_00", "REM_01", "REM_02",
          "REM_03", "REM_04", "REM_05", "REM_06", "REM_07", "REM_08", "REM_09", "REM_15", "REM_16", "SCEN_Y01"]
FPS = 30

PX = 18             # letter size (pixels)
OUT = 2             # outline width
GH = 30             # glyph cell height in the font texture
ADV_EXTRA = 0       # extra spacing between letters
LINE = 24           # line step on screen
BOTTOM = 404        # top of the last line's cell (frame buffer rows; the TV shows 16..463)
WRAP = 576          # widest line
CENTRE = 320
MAXG = 200          # letters per subtitle

GAME_END = 0x605CC0 # end of the game's data (.bss end) = old heap start
ORG = 0x605D00      # our block: the start-up code's clearing loop also writes the 16 bytes at GAME_END
ELF_BASE = 0x100000 - 0x1000      # file offset = address - ELF_BASE in the game's block
HOOKS = {0x161F80: (0x0C058B46, "SUB_INIT"), 0x162248: (0x0C0587BE, "SUB_KICK")}
HEAP_LUI, HEAP_ADDIU, HEAP_PTR = 0x10006C, 0x100074, 0x5EE3CC
FONT_W, FONT_H = 64, 1024       # the GS allows textures up to 1024 (TW/TH 10)
# GS addresses (blocks of 256 bytes; a page = 32 blocks) for frame buffer A (page 0) and B (page 150)
BUF_PAGE = (0, 150)


def font_tbp(buf):
    return (BUF_PAGE[buf] + 140) * 32 + 8


def clut_cbp(buf):
    return BUF_PAGE[buf] * 32


# ---------------------------------------------------------------------------------------------- the font
def palette():
    """15 (brightness, opacity) pairs: index 0 see-through, 1-4 black at 1/4..1 opacity, 5-15 grey..white."""
    pal = [(0.0, 0.0)] + [(0.0, a / 4) for a in range(1, 5)] + [(l / 10, 1.0) for l in range(0, 11)]
    return pal


def render_glyph(ch, font):
    from PIL import Image, ImageDraw, ImageFilter
    S = 8
    box = font.getbbox(ch)
    adv = font.getlength(ch) / S
    w = max(1, int(np.ceil(max(adv, box[2] / S))) + 2 * OUT + 2)
    big = Image.new("L", (w * S, GH * S), 0)
    ImageDraw.Draw(big).text(((OUT + 1) * S, int((OUT + PX * 1.05) * S)), ch, font=font, fill=255, anchor="ls")
    fill = np.asarray(big.resize((w, GH), Image.LANCZOS), dtype=np.float32) / 255
    ring = big.filter(ImageFilter.MaxFilter(2 * OUT * S + 1))
    edge = np.asarray(ring.resize((w, GH), Image.LANCZOS), dtype=np.float32) / 255
    alpha = np.maximum(edge, fill)
    lum = np.where(alpha > 0.01, fill / np.maximum(alpha, 0.01), 0)
    pal = palette()
    pa = np.array([p[1] for p in pal]), np.array([p[0] * p[1] for p in pal])
    d = (alpha[..., None] - pa[0]) ** 2 + (lum[..., None] * alpha[..., None] - pa[1]) ** 2
    idx = d.argmin(axis=2).astype(np.uint8)
    cols = np.nonzero(idx.any(axis=0))[0]
    if len(cols) == 0:
        return np.zeros((GH, 0), np.uint8), int(round(adv)), 0
    x0 = int(cols.min())
    return idx[:, x0:cols.max() + 1], int(round(adv)) + ADV_EXTRA, x0 - (OUT + 1)


def build_font():
    """-> font texture (FONT_H x FONT_W indices), glyph table {code: (u, v, w, adv, xoff)}."""
    from PIL import ImageFont
    font = ImageFont.truetype(TTF, PX * 8)
    tex = np.zeros((FONT_H, FONT_W), np.uint8)
    table = {}
    u = v = 0
    for code in range(32, 127):
        img, adv, xoff = render_glyph(chr(code), font)
        w = img.shape[1]
        if w == 0:
            table[code] = (0, 0, 0, adv, 0)
            continue
        if u + w > FONT_W:
            u, v = 0, v + GH
        assert v + GH <= FONT_H, "font texture full"
        tex[v:v + GH, u:u + w] = img
        table[code] = (u, v, w, adv, xoff)
        u += w + 1
    return tex, table, v + GH


# ---------------------------------------------------------------------------------------------- the text
def seconds(t):
    if isinstance(t, (int, float)):
        return float(t)
    m = re.match(r"^(\d+):(\d+(?:\.\d+)?)$", t)
    return int(m.group(1)) * 60 + float(m.group(2)) if m else float(t)


def clean(text):
    for a, b in (("’", "'"), ("‘", "'"), ("“", '"'), ("”", '"'), ("…", "..."),
                 ("—", "--"), ("–", "-"), ("é", "e")):
        text = text.replace(a, b)
    bad = [c for c in text if not (32 <= ord(c) < 127 or c == "\n")]
    if bad:
        raise SystemExit("moviesubs: letters not in the font: %r in %r" % (bad, text))
    return text


def width(line, table):
    return sum(table[ord(c)][3] for c in line)


def wrap(text, table):
    lines = []
    for para in clean(text).split("\n"):
        cur = ""
        for word in para.split():
            t = (cur + " " + word).strip()
            if cur and width(t, table) > WRAP:
                lines.append(cur)
                cur = word
            else:
                cur = t
        lines.append(cur)
    if len(lines) > 2:
        raise SystemExit("moviesubs: more than 2 lines: %r" % text)
    return lines


def records(subs, table):
    """One movie's list -> bytes: per subtitle u16 start, end, size, nlines; per line u16 x, y, n, chars
    (padded to even); ends with start 0xFFFF."""
    out = bytearray()
    last = -1
    for start, end, text in sorted(subs, key=lambda s: seconds(s[0])):
        f0, f1 = int(round(seconds(start) * FPS)), int(round(seconds(end) * FPS))
        assert f0 >= last and f1 > f0, (start, end, text)
        last = f1
        lines = wrap(text, table)
        body = bytearray()
        y = BOTTOM - LINE * (len(lines) - 1)
        for line in lines:
            x = CENTRE - width(line, table) // 2
            chars = line.encode("ascii")
            body += struct.pack("<3H", x, y, len(chars)) + chars + (b"\0" if len(chars) % 2 else b"")
            y += LINE
        out += struct.pack("<4H", f0, f1, 8 + len(body), len(lines)) + body
    return bytes(out + struct.pack("<4H", 0xFFFF, 0xFFFF, 8, 0))


def load():
    if not os.path.exists(SUBS):
        return {}
    data = json.load(open(SUBS, encoding="utf-8"))
    return {k: v for k, v in data.items() if not k.startswith("_") and v}


# ---------------------------------------------------------------------------------------------- GS packets
def gif_tag(nloop, eop, flg, nreg, regs):
    lo = nloop | (eop << 15) | (flg << 58) | (nreg << 60)
    return struct.pack("<QQ", lo, regs)


def ad(reg, value):
    return struct.pack("<QQ", value, reg)


def dma_tag(qwc, tid, addr=0):
    return struct.pack("<IIQ", qwc | (tid << 28), addr, 0)


BITBLTBUF, TRXPOS, TRXREG, TRXDIR = 0x50, 0x51, 0x52, 0x53


def upload(dbp, dbw, psm, w, h):
    return (gif_tag(4, 0, 0, 1, 0xE) + ad(BITBLTBUF, (dbp << 32) | (dbw << 48) | (psm << 56)) + ad(TRXPOS, 0)
            + ad(TRXREG, w | (h << 32)) + ad(TRXDIR, 0))


def static_packet(buf, font_addr, font_qwc, font_rows, dyn_addr):
    """Upload font + colours, set up drawing into frame buffer `buf`; ends with NEXT -> dyn."""
    head = upload(font_tbp(buf), 2, 0x14, FONT_W, font_rows) + gif_tag(font_qwc, 0, 2, 0, 0)
    out = dma_tag(len(head) // 16, 1) + head
    out += dma_tag(font_qwc, 3, font_addr)
    clut = b"".join(struct.pack("<4B", int(round(l * 255)), int(round(l * 255)), int(round(l * 255)),
                                int(round(a * 128))) for l, a in palette())
    fbp = BUF_PAGE[buf]
    tex0 = (font_tbp(buf) | (2 << 14) | (0x14 << 20) | (6 << 26) | (10 << 30) | (1 << 34) | (1 << 35)
            | (clut_cbp(buf) << 37) | (0 << 51) | (0 << 55) | (0 << 56) | (1 << 61))
    env = [(0x4C, fbp | (10 << 16)),               # FRAME_1: FBP, FBW 10 (640), CT32, no mask
           (0x4E, (1 << 32)),                      # ZBUF_1: ZMSK
           (0x18, 0),                              # XYOFFSET_1
           (0x40, 639 << 16 | (479 << 48)),        # SCISSOR_1 0..639, 0..479
           (0x47, (1 << 16) | (1 << 17)),          # TEST_1: ZTE, ZTST always
           (0x42, 0x44),                           # ALPHA_1: (Cs - Cd) * As + Cd
           (0x49, 0), (0x4A, 0),                   # PABE, FBA_1
           (0x45, 0), (0x46, 1), (0x1A, 1),        # DTHE off, COLCLAMP, PRMODECONT
           (0x3F, 0),                              # TEXFLUSH
           (0x14, 0),                              # TEX1_1: nearest
           (0x08, 1 | (1 << 2)),                   # CLAMP_1: clamp
           (0x06, tex0),                           # TEX0_1 (loads the colours)
           (0x00, 6 | (1 << 4) | (1 << 6) | (1 << 8))]   # PRIM: sprite, textured, blended, UV
    if os.environ.get("YM_SUBDEBUG"):                  # plain red boxes instead of letters
        env[-1] = (0x00, 6)
        env.insert(-1, (0x01, 0xFF | (0x80 << 24)))
    body = (upload(clut_cbp(buf), 1, 0, 8, 2) + gif_tag(4, 0, 2, 0, 0) + clut
            + gif_tag(len(env), 0, 0, 1, 0xE) + b"".join(ad(r, v) for r, v in env))
    out += dma_tag(len(body) // 16, 2, dyn_addr) + body
    return out


# ---------------------------------------------------------------------------------------------- code
CODE = r"""
SUB_INIT:
    la    t0, STATE
    sw    zero, 0(t0)            # frame counter
    sw    zero, 4(t0)            # subtitle list (none)
    sw    zero, 8(t0)            # END tag address, packet A
    sw    zero, 12(t0)           # END tag address, packet B
    lui   t1, 0x60
    lw    t1, -0x7108(t1)        # DAT_005f8ef8: movie number
    sltiu t2, t1, NMOVIES
    beq   t2, zero, init_done
    sll   t1, t1, 2
    la    t2, TABLE
    addu  t2, t2, t1
    lw    t2, 0(t2)
    sw    t2, 4(t0)
init_done:
    j     0x162d18
    nop

SUB_KICK:                        # a0 = packet (passed on to 0x161ef8)
    la    t0, STATE
    sw    a0, 20(t0)
    lw    t1, 0(t0)              # this frame's number
    addiu t2, t1, 1
    sw    t2, 0(t0)
    lw    t3, 4(t0)              # subtitle list
    beq   t3, zero, kick_go
    nop
    lui   t4, 0x60
    lw    t4, -0x70f8(t4)        # DAT_005f8f08: packet A
    li    t5, 0
    beq   a0, t4, have_buf
    nop
    li    t5, 1
have_buf:                        # t5 = buffer (0 A, 1 B)
    sll   t6, t5, 2
    addu  t6, t6, t0
    lw    t7, 8(t6)              # saved END tag address (uncached) or 0
    bne   t7, zero, have_tag
    nop
    lui   t7, 0x2000
    or    t7, t7, a0             # walk the chain (uncached)
    li    t8, 30000
walk:
    lw    t9, 0(t7)
    srl   v0, t9, 28
    andi  v0, v0, 7
    addiu v1, zero, 7
    beq   v0, v1, found
    addiu v1, zero, 2
    beq   v0, v1, found
    addiu v1, zero, 1
    beq   v0, v1, w_cnt
    addiu v1, zero, 3
    beq   v0, v1, w_ref
    addiu v1, zero, 4
    beq   v0, v1, w_ref
    nop
    b     kick_go                # unexpected tag: leave the packet alone
    nop
w_cnt:
    andi  v0, t9, 0xffff
    sll   v0, v0, 4
    addu  t7, t7, v0
w_ref:
    addiu t8, t8, -1
    beq   t8, zero, kick_go
    nop
    b     walk
    addiu t7, t7, 16
found:
    sw    t7, 8(t6)
have_tag:                        # t7 = END/NEXT tag of the movie packet (uncached)
find:                            # skip subtitles already over (list pointer moves on)
    lhu   v0, 0(t3)              # start
    li    v1, 0xffff
    beq   v0, v1, none
    lhu   v1, 2(t3)              # end
    sltu  v1, t1, v1
    bne   v1, zero, cand
    nop
    lhu   v1, 4(t3)
    addu  t3, t3, v1
    b     find
    sw    t3, 4(t0)
cand:
    sltu  v1, t1, v0             # before its start: nothing yet
    bne   v1, zero, none
    nop
    # build the letters: dyn = DYN + buffer * DYNSIZE, uncached
    la    t8, DYN
    li    v1, DYNSIZE
    beq   t5, zero, dyn_a
    nop
    addu  t8, t8, v1
dyn_a:
    lui   v1, 0x2000
    or    t8, t8, v1
    addiu t9, t8, 32             # write pointer
    li    t4, 0                  # letters
    lhu   t6, 6(t3)              # lines
    addiu t3, t3, 8
line:
    beq   t6, zero, lines_done
    nop
    lhu   a1, 0(t3)              # pen x
    lhu   a2, 2(t3)              # y
    lhu   a3, 4(t3)              # letters in the line
    addiu t3, t3, 6
    addu  v0, t3, a3             # next line: after the letters, even
    addiu v0, v0, 1
    srl   v0, v0, 1
    sll   v0, v0, 1
    sw    v0, 16(t0)             # (scratch)
chr:
    beq   a3, zero, line_end
    nop
    lbu   v0, 0(t3)
    addiu t3, t3, 1
    addiu a3, a3, -1
    sll   v0, v0, 4              # glyph entry: u, v, w, advance, x offset (16 bytes)
    la    v1, GLYPHS
    addu  v0, v0, v1
    lhu   t2, 4(v0)              # w
    beq   t2, zero, chr_adv
    nop
    sltiu v1, t4, MAXG
    beq   v1, zero, chr_adv
    nop
    lhu   v1, 0(v0)              # u
    sll   v1, v1, 4
    lhu   t5, 2(v0)              # v
    sll   t5, t5, 20
    or    v1, v1, t5
    sw    v1, 0(t9)              # UV (u, v)
    sw    zero, 4(t9)
    lh    t1, 8(v0)              # x offset
    addu  t1, t1, a1
    sll   t1, t1, 4
    sll   t5, a2, 20
    or    t1, t1, t5
    sw    t1, 8(t9)              # XYZ2 (x, y)
    sw    zero, 12(t9)
    sll   t5, t2, 4              # w (pixels, 12.4)
    lui   a0, GH16               # (a0 is put back from 20(t0) before the kick)
    addu  t5, t5, a0
    addu  v1, v1, t5
    sw    v1, 16(t9)             # UV (u + w, v + GH)
    sw    zero, 20(t9)
    addu  t1, t1, t5
    sw    t1, 24(t9)             # XYZ2 (x + w, y + GH)
    sw    zero, 28(t9)
    addiu t9, t9, 32
    addiu t4, t4, 1
chr_adv:
    lhu   v1, 6(v0)              # advance
    b     chr
    addu  a1, a1, v1
line_end:
    lw    t3, 16(t0)
    b     line
    addiu t6, t6, -1
lines_done:
    beq   t4, zero, none
    nop
    sll   v0, t4, 1              # END tag: qwc = 1 + 2 * letters
    addiu v0, v0, 1
    lui   v1, 0x7000
    or    v0, v0, v1
    sw    v0, 0(t8)
    sw    zero, 4(t8)
    li    v0, 0x8000             # GIF tag: REGLIST, 4 regs (UV XYZ2 UV XYZ2), EOP
    or    v0, v0, t4
    sw    v0, 16(t8)
    li    v0, 0x44000000
    sw    v0, 20(t8)
    li    v0, 0x5353
    sw    v0, 24(t8)
    sw    zero, 28(t8)
    # link: movie END tag -> NEXT to the static packet of this buffer
    la    v0, STATIC_A
    lw    t5, 8(t0)
    beq   t5, t7, link
    nop
    la    v0, STATIC_B
link:
    lui   v1, 0x2000
    sw    v1, 0(t7)              # NEXT, qwc 0
    sw    v0, 4(t7)
    b     kick_go
    nop
none:                            # no subtitle: plain END tag
    lui   v1, 0x7000
    sw    v1, 0(t7)
    sw    zero, 4(t7)
kick_go:
    lw    a0, 20(t0)             # the packet, as it came
    j     0x161ef8
    nop
"""


def build_blob(subs):
    tex, table, rows = build_font()
    rows = (rows + 7) // 8 * 8
    font_bytes = (tex[:rows, 0::2] | (tex[:rows, 1::2] << 4)).astype(np.uint8).tobytes()
    font_qwc = len(font_bytes) // 16
    lists = {MOVIES.index(k): records(v, table) for k, v in subs.items()}
    g8 = bytearray(128 * 16)
    for code, (u, v, w, adv, xoff) in table.items():
        struct.pack_into("<5h", g8, code * 16, u, v, w, adv, xoff)
    dynsize = 32 + 32 * MAXG
    ext = {"NMOVIES": len(MOVIES), "MAXG": MAXG, "DYNSIZE": dynsize, "GH16": GH << 4}

    def layout(code_len):
        a = (ORG + code_len + 15) & ~15
        pos = {"STATE": a}
        a += 32
        pos["TABLE"] = a
        a += 4 * len(MOVIES)
        a = (a + 15) & ~15
        pos["GLYPHS"] = a
        a += len(g8)
        for n in sorted(lists):
            pos["L%d" % n] = a
            a += (len(lists[n]) + 3) & ~3
        a = (a + 63) & ~63
        pos["FONT"] = a
        a += len(font_bytes)
        a = (a + 15) & ~15
        st = len(static_packet(0, 0, font_qwc, rows, 0))
        pos["STATIC_A"] = a
        a += st
        pos["STATIC_B"] = a
        a += st
        pos["DYN"] = a
        a += 2 * dynsize
        pos["END"] = (a + 255) & ~255
        return pos

    src = CODE
    code, _ = mipsasm.assemble(src, ORG, dict(ext, **layout(0x1000)), ee=True)
    pos = layout(len(code))
    code, sym = mipsasm.assemble(src, ORG, dict(ext, **pos), ee=True)
    assert layout(len(code)) == pos
    blob = bytearray(pos["END"] - ORG)
    blob[0:len(code)] = code
    for n in range(len(MOVIES)):
        if n in lists:
            struct.pack_into("<I", blob, pos["TABLE"] - ORG + 4 * n, pos["L%d" % n])
            blob[pos["L%d" % n] - ORG:pos["L%d" % n] - ORG + len(lists[n])] = lists[n]
    blob[pos["GLYPHS"] - ORG:pos["GLYPHS"] - ORG + len(g8)] = g8
    blob[pos["FONT"] - ORG:pos["FONT"] - ORG + len(font_bytes)] = font_bytes
    for buf, key in ((0, "STATIC_A"), (1, "STATIC_B")):
        p = static_packet(buf, pos["FONT"], font_qwc, rows, pos["DYN"] + buf * dynsize)
        blob[pos[key] - ORG:pos[key] - ORG + len(p)] = p
    return bytes(blob), sym, pos, tex[:rows], table


def patch_elf(elf, blob, sym, end):
    """Add the blob as a second loaded block at ORG and move the heap start to `end`."""
    e = bytearray(elf)
    phoff, = struct.unpack_from("<I", e, 0x1C)
    phnum, = struct.unpack_from("<H", e, 0x2C)
    assert phnum == 1, "program already patched"
    t, off, va, pa, fs, ms, fl, al = struct.unpack_from("<8I", e, phoff)
    assert va + ms == GAME_END, hex(va + ms)

    def word(addr):
        return struct.unpack_from("<I", e, addr - ELF_BASE)[0]

    def put(addr, value):
        struct.pack_into("<I", e, addr - ELF_BASE, value & 0xFFFFFFFF)

    for addr, (orig, label) in HOOKS.items():
        assert word(addr) == orig, "%x: %08x" % (addr, word(addr))
        put(addr, 0x0C000000 | (sym[label] >> 2) & 0x3FFFFFF)
    assert word(HEAP_LUI) == 0x3C040060 and word(HEAP_ADDIU) == 0x24845CC0, "heap start code"
    assert word(HEAP_PTR) == GAME_END, "heap pointer"
    put(HEAP_LUI, 0x3C040000 | ((end + 0x8000) >> 16))
    put(HEAP_ADDIU, 0x24840000 | (end & 0xFFFF))
    put(HEAP_PTR, end)
    pos = (len(e) + 63) & ~63
    e += bytes(pos - len(e)) + blob
    struct.pack_into("<8I", e, phoff + 32, 1, pos, ORG, ORG, len(blob), len(blob), 7, 0x10)
    struct.pack_into("<H", e, 0x2C, 2)
    return bytes(e)


def apply(a, preview=None):
    subs = load()
    if not ENABLED or not subs:
        return 0
    blob, sym, pos, tex, table = build_blob(subs)
    elf = a.blob("ELF")
    new = patch_elf(bytes(elf), blob, sym, pos["END"])
    elf[:] = new
    a.dirty.add("ELF")
    if preview:
        os.makedirs(preview, exist_ok=True)
        save_preview(subs, tex, table, preview)
    return sum(len(v) for v in subs.values())


def save_preview(subs, tex, table, outdir):
    """Each subtitle drawn as the game would (from the font texture), on grey."""
    from PIL import Image
    pal = palette()
    for name, items in subs.items():
        frames = []
        for start, end, text in items:
            img = np.full((480, 640, 3), 90, np.float32)
            lines = wrap(text, table)
            y = BOTTOM - LINE * (len(lines) - 1)
            for line in lines:
                x = CENTRE - width(line, table) // 2
                for c in line:
                    u, v, w, adv, xoff = table[ord(c)]
                    if w:
                        g = tex[v:v + GH, u:u + w]
                        al = np.array([p[1] for p in pal])[g][..., None]
                        lu = np.array([p[0] for p in pal])[g][..., None] * 255
                        reg = img[y:y + GH, x + xoff:x + xoff + w]
                        reg[:] = reg * (1 - al) + lu * al
                    x += adv
                y += LINE
            frames.append(img[16:464])
        Image.fromarray(np.vstack(frames).astype(np.uint8)).save(os.path.join(outdir, name + ".png"))


def main(argv):
    from archive import Archives
    prev = argv[argv.index("--preview") + 1] if "--preview" in argv else None
    a = Archives()
    n = apply(a, prev)
    blob, sym, pos, tex, table = build_blob(load())
    print(n, "movie subtitles; block %x-%x (%d bytes), heap now starts at %x" % (ORG, pos["END"], pos["END"] - ORG,
                                                                              pos["END"]))
    print("  code: SUB_INIT %x SUB_KICK %x; font %d rows" % (sym["SUB_INIT"], sym["SUB_KICK"], tex.shape[0]))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
