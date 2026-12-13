#!/usr/bin/env python3
"""
Which clips of a voice file the game can ever play (2026-12-13, for the narration file N00).

Voices start only through scene-script command 63 (63 00 FILE VAR | table offset; the program has no other
caller of the voice start $1609C8). Every sub-file is scanned in every place it sits (also the shared names such
as dat/dummy.dat): each play command of FILE whose table is the file's clip table, and the clip number set
right before it (0B 00 VAR 00 value). Prints the clips played and the clips never played.

  python -X utf8 tools/narr_usage.py [FILE=48]
"""
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "ps2"))
from archive import Archives, SECTOR  # noqa: E402
import datamap  # noqa: E402

SIG = {48: struct.pack("<IIII", 80, 214, 294, 119)}   # N00 table entries 1-2 (sector, count)


def main(argv):
    f = int(argv[0]) if argv else 48
    a = Archives()
    played, loose, seen, n = {}, [], set(), 0
    for arch, sec, cnt, name in sorted(a.refs):
        if (arch, sec) in seen:
            continue
        seen.add((arch, sec))
        d = bytes(a.blob(datamap.ARCH[arch])[sec * SECTOR:(sec + cnt) * SECTOR])
        p = d.find(SIG[f])
        if p < 0:
            continue
        tab = p - 8
        for q in range(8, len(d) - 8, 4):
            if d[q] == 0x63 and d[q + 1] == 0 and d[q + 2] == f and struct.unpack_from("<I", d, q + 4)[0] == tab:
                n += 1
                r = q - 8
                if d[r] == 0x0B and d[r + 1] == 0 and d[r + 2] == d[q + 3] and d[r + 3] == 0:
                    played.setdefault(struct.unpack_from("<i", d, r + 4)[0], []).append(name[4:-4])
                else:
                    loose.append("%s@%d:%x" % (name, sec, q))
    total = (len(d) and max(played) + 1) if played else 0
    print("%d play commands; clip number not set right before: %s" % (n, loose or "none"))
    for i in sorted(played):
        print("  clip %3d: %s" % (i, " ".join(sorted(set(played[i])))))
    print("never played:", [i for i in range(137 if f == 48 else total) if i not in played])


if __name__ == "__main__":
    main(sys.argv[1:])
