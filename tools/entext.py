#!/usr/bin/env python3
"""
English text -> the game's 80-byte character records (one record per letter, proportional spacing).

Record (20 little-endian words), as the game's own dialogue records (NOTES.md "Text"):
  w0 flags (0x10 = first letter of a new line), w1 glyph * 180, w4 texture width (1/16 px),
  w5 texture height 0x120, w6 w7 runtime cache u,v (0), w8-w11 constants, w12 w13 x0 y0, w15 = 1,
  w16 w17 x1 y1, w19 = 1. Units: x 1/16 px (one Japanese letter = 0x120), y 0x90 per line.
A message ends with the word 0xFFFFFFFF (then 12 zero bytes, as in the game's files).

Layout follows the Japanese dialogue box: first line starts after the speaker name (FIRST_X), the next lines
at INDENT; a line may run to MAX_X (18 Japanese letters after the indent, the widest the game uses).
Words wrap; "\\n" forces a new line.
"""
import json
import os
import struct

HERE = os.path.dirname(os.path.abspath(__file__))
FONT = json.load(open(os.path.join(HERE, "enfont.json"), encoding="utf-8"))
CONST = (0x21411A40, 0x20070806, 6, 0)
UNIT = 16
LINE_Y = 0x90
FIRST_X = 0x5A0       # after "Name:" (5 Japanese cells)
INDENT = 0x120
MAX_X = 0x120 * 19


def width(text):
    return sum(FONT.get(c, FONT["?"])["width"] for c in text)


def wrap(text, first_x=FIRST_X, indent=INDENT, max_x=MAX_X):
    """Split into lines: [(start x, text)]."""
    lines, x0 = [], first_x
    for para in text.split("\n"):
        cur = ""
        for word in para.split(" "):
            trial = (cur + " " + word) if cur else word
            if cur and x0 + width(trial) * UNIT > max_x:
                lines.append((x0, cur))
                x0, cur = indent, word
            else:
                cur = trial
        lines.append((x0, cur))
        x0 = indent
    return lines


def records(text, first_x=FIRST_X, indent=INDENT, max_x=MAX_X, y0=0):
    out = bytearray()
    for n, (x, line) in enumerate(wrap(text, first_x, indent, max_x)):
        y = y0 + n * LINE_Y
        first = True
        for c in line:
            t = FONT.get(c, FONT["?"])
            w = t["width"] * UNIT
            if t["glyph"] is not None:
                flags = 0x10 if (first and n) else 0
                out += struct.pack("<20I", flags, t["glyph"] * 180, 0, 0, w, 0x120, 0, 0, *CONST,
                                   x, y, 0, 1, x + w, y + LINE_Y, 0, 1)
                first = False
            x += w
    return bytes(out) + struct.pack("<I", 0xFFFFFFFF) + bytes(12)


def message_end(data, off):
    p = off
    while struct.unpack_from("<I", data, p)[0] != 0xFFFFFFFF:
        p += 80
    return p + 16


def repoint(data, old_off, new_off, table_start=None):
    """Change the (single) offset-table word holding old_off to new_off. Returns the table position."""
    hits = [p for p in range(0, old_off, 4) if struct.unpack_from("<I", data, p)[0] == old_off]
    if table_start is not None:
        hits = [p for p in hits if p >= table_start]
    if len(hits) != 1:
        raise ValueError("offset %x found %d times in the table area" % (old_off, len(hits)))
    struct.pack_into("<I", data, hits[0], new_off)
    return hits[0]


def append_message(data, old_off, text, **kw):
    """Append English records for the message at old_off at the end of the file data (16-aligned) and point the
    file's offset table at them. Returns the new bytearray."""
    data = bytearray(data)
    used = len(data.rstrip(b"\0"))
    new_off = (used + 16 + 15) & ~15     # keep 16+ bytes after the last data
    rec = records(text, **kw)
    data[new_off:new_off + len(rec)] = rec
    repoint(data, old_off, new_off)
    return data
