#!/usr/bin/env python3
"""
Words in pictures (milestone 8): menus whose labels are pieces cut from 4-bit "word sheets" in a .vrm file.

A screen's sub-file (dat/organize.dat ...) holds ready-made GS drawing packets (tools/sprites.py); each packet
cuts a rectangle (UV) from a picture at a GS address (TBP) and draws it on screen (XY). The pictures of the
.vrm the screen loads sit at GS address 0x1AC0 + entry id * 0x80 (checked on the title screen). Word sheets
are "32-bit 128x64" entries that really hold 4-bit 256x256 pictures (vrm.decode_packed4).

  python -X utf8 tools/picwords.py list SCREEN      -> captures/m8/SCREEN_pieces.png + work/pic_SCREEN.tsv:
                                                       every distinct piece (number, TBP, UV, use count,
                                                       first screen XY) on the screen's word sheets
  from picwords import apply; apply(archives)       in tools/build.py: script/pictures/*.tsv

script/pictures/SCREEN.tsv: "TBP<TAB>u0,v0,u1,v1<TAB>English[<TAB>options]" (lines starting # are notes).
The English is drawn into the same rectangle (same palette level as the Japanese pixels), so nothing on
screen moves; text too wide is narrowed (down to MIN_SQUEEZE, then made smaller). Options:
  left / right    align in the rectangle (default: centre)
  px=N            letter size (default: from the rectangle height)
  italic          slanted letters (for the italic Japanese headings)
(Pillow + numpy: no -I)
"""
import os
import struct
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "ps2"))
import sprites  # noqa: E402
import vrm  # noqa: E402

TTF = os.path.join(HERE, "from_ps1", "fonts", "DejaVuSans-Bold.ttf")
BASE = 0x1AC0           # GS address of entry id 0
MIN_SQUEEZE = 0.62
# screen sub-file -> the .vrm it loads (word sheets are found in it)
SCREENS = {
    "organize": ("dat/organize.dat", "vrm/menyuu01.vrm"),
    "result": ("dat/result.dat", "vrm/menyuu02.vrm"),
    "factory": ("dat/factory.dat", "vrm/menyuu03.vrm"),
    "mload": ("dat/mload.dat", "vrm/menyuu04.vrm"),
    "msave": ("dat/msave.dat", "vrm/menyuu04.vrm"),
}


def sheets(d):
    """{TBP: (texture entry, 256x256 index array)} for the packed 4-bit entries of a vrm."""
    tex, _ = vrm.parse(d)
    out = {}
    for t in tex:
        if t["psm"] == 0 and t["w"] == 128 and t["h"] == 64:
            vals = vrm.unswizzle4(d[t["off"]:t["off"] + t["w"] * t["h"] * 4], 256, 256)
            out[BASE + t["id"] * 0x80] = (t, np.array(vals, dtype=np.uint8).reshape(256, 256))
    return out


def pieces(dat, sh):
    """Distinct (TBP, UV) pieces on the word sheets: [(tbp, uv, [sprites])] in sheet order."""
    S = [s for s in sprites.sprites(dat) if s["tbp"] in sh and s["psm"] == 0x14]
    groups = {}
    for s in S:
        groups.setdefault((s["tbp"], tuple(int(round(c)) for c in s["uv"])), []).append(s)
    return sorted(((k[0], k[1], v) for k, v in groups.items()), key=lambda g: (g[0], g[1][1], g[1][0]))


def list_screen(a, screen):
    from PIL import Image, ImageDraw
    sub, vr = SCREENS[screen]
    d = a.read(vr)
    sh = sheets(d)
    ps = pieces(a.read(sub), sh)
    grey = np.arange(16, dtype=np.uint8) * 17
    tiles = []
    with open(os.path.join(ROOT, "work", "pic_%s.tsv" % screen), "w", encoding="utf-8") as o:
        for i, (tbp, uv, ss) in enumerate(ps):
            u0, v0, u1, v1 = uv
            x0, y0, x1, y1 = ss[0]["xy"]
            o.write("%d\t%x\t%d,%d,%d,%d\t%d\t%d,%d,%d,%d\n" % (i, tbp, u0, v0, u1, v1, len(ss), x0, y0, x1, y1))
            if u1 > u0 and v1 > v0:
                crop = Image.fromarray(grey[sh[tbp][1][v0:v1, u0:u1]])
                tiles.append((i, "%d %x %d,%d %dx%d" % (i, tbp, u0, v0, u1 - u0, v1 - v0),
                              crop.resize((crop.width * 2, crop.height * 2), Image.NEAREST)))
    width, x, y, rowh, places = 1600, 0, 0, 0, []
    for i, label, im in tiles:
        w = max(im.width, 8 * len(label))
        if x + w > width:
            x, y, rowh = 0, y + rowh + 16, 0
        places.append((x, y, label, im))
        x += w + 8
        rowh = max(rowh, im.height)
    out = Image.new("RGB", (width, y + rowh + 16), (40, 40, 90))
    dr = ImageDraw.Draw(out)
    for x, y, label, im in places:
        out.paste(im.convert("RGB"), (x, y + 13))
        dr.text((x, y), label, fill=(255, 255, 0))
    path = os.path.join(ROOT, "captures", "m8", "%s_pieces.png" % screen)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    out.save(path)
    print(len(ps), "pieces ->", path)


def render(text, w, h, px=None, align="centre", italic=False):
    """-> float array (h, w) 0..1: TEXT drawn white, anti-aliased, fitted into w x h."""
    from PIL import Image, ImageDraw, ImageFont
    px = px or max(8, int(h * 0.8))
    while True:
        font = ImageFont.truetype(TTF, px * 8)
        box = font.getbbox(text)
        cap = font.getbbox("H")
        tw = (box[2] - box[0]) / 8 + (px * 0.25 if italic else 0)
        if tw * MIN_SQUEEZE <= w - 2 or px <= 8:
            break
        px -= 1
    big = Image.new("L", (box[2] - box[0] + 16 + (px * 2 if italic else 0), h * 8), 0)
    ImageDraw.Draw(big).text((8 - box[0], (h * 8 - (cap[3] - cap[1])) // 2 - cap[1]), text, font=font, fill=255)
    if italic:
        sh = 0.25
        big = big.transform(big.size, Image.AFFINE, (1, sh, -sh * big.height, 0, 1, 0), Image.BICUBIC)
    nw = max(1, min(w - 2, int(round(big.width / 8))))
    small = big.resize((nw, h), Image.LANCZOS)
    out = np.zeros((h, w), dtype=np.float32)
    x = {"left": 1, "right": w - 1 - nw}.get(align, (w - nw) // 2)
    out[:, x:x + nw] = np.asarray(small, dtype=np.float32) / 255
    return out


def load_specs(screen):
    path = os.path.join(ROOT, "script", "pictures", screen + ".tsv")
    if not os.path.exists(path):
        return []
    out = []
    for line in open(path, encoding="utf-8"):
        if not line.strip() or line.startswith("#"):
            continue
        f = line.rstrip("\n").split("\t")
        opts = f[3].split() if len(f) > 3 else []
        out.append((int(f[0], 16), tuple(int(c) for c in f[1].split(",")), f[2].replace("\\n", "\n"), opts))
    return out


def apply(a, only=None):
    """Draw the English of script/pictures/*.tsv into the word sheets. -> number of pieces drawn."""
    done, n = set(), 0
    for screen, (sub, vr) in SCREENS.items():
        if only and screen not in only:
            continue
        specs = load_specs(screen)
        if not specs or vr in done:
            continue
        done.add(vr)
        d = bytearray(a.read(vr))
        sh = sheets(bytes(d))
        for tbp, (u0, v0, u1, v1), text, opts in specs:
            img = sh[tbp][1]
            top = int(img[v0:v1, u0:u1].max()) or 15
            px = next((int(o[3:]) for o in opts if o.startswith("px=")), None)
            align = "left" if "left" in opts else "right" if "right" in opts else "centre"
            lines = text.split("\n")
            img[v0:v1, u0:u1] = 0
            lh = (v1 - v0) // len(lines)
            for k, line in enumerate(lines):
                r = render(line, u1 - u0, lh, px, align, "italic" in opts)
                img[v0 + k * lh:v0 + (k + 1) * lh, u0:u1] = np.rint(r * top).astype(np.uint8)
            n += 1
        for tbp, (t, img) in sh.items():
            packed = vrm.swizzle4(img.flatten().tolist(), 256, 256)
            d[t["off"]:t["off"] + len(packed)] = packed
        a.replace(vr, bytes(d))
    return n


def main(argv):
    from archive import Archives
    a = Archives()
    if argv[:1] == ["list"]:
        for screen in argv[1:] or SCREENS:
            list_screen(a, screen)
        return 0
    print(apply(a), "picture words drawn")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
