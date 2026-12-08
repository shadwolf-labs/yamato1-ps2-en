#!/usr/bin/env python3
"""Milestone 12, memory: how much every translated sub-file grew.

Runs the normal build (files only, nothing written to a disc) while recording each sub-file's size before and
after; prints the biggest growths and every battle container (spa/spd: loaded whole into the heap). Writes
work/sizecheck.tsv (name, original bytes, new bytes).

  python -X utf8 tools/sizecheck.py          (Pillow + numpy: no -I)
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "ps2"))
import archive  # noqa: E402

ROOT = os.path.dirname(HERE)
sizes = {}
_orig_replace = archive.Archives.replace


def replace(self, name, new):
    if name not in sizes:
        sizes[name] = [len(self.read(name)), 0]
    sizes[name][1] = len(new)
    return _orig_replace(self, name, new)


archive.Archives.replace = replace


def main():
    import build
    build.build(os.path.join(ROOT, "unused.iso"), None, True)
    rows = sorted(sizes.items(), key=lambda kv: kv[1][1] - kv[1][0], reverse=True)
    with open(os.path.join(ROOT, "work", "sizecheck.tsv"), "w", encoding="utf-8") as f:
        for n, (a, b) in rows:
            f.write("%s\t%d\t%d\n" % (n, a, b))
    print("\n%d sub-files changed. Biggest growth:" % len(rows))
    for n, (a, b) in rows[:15]:
        print("  %-28s %10d -> %10d  (+%d KB)" % (n, a, b, (b - a) // 1024))
    print("Battle containers:")
    for n, (a, b) in sorted(rows):
        if os.path.basename(n).startswith(("spa", "spd")):
            print("  %-28s %10d -> %10d  (+%d KB)" % (n, a, b, (b - a) // 1024))


if __name__ == "__main__":
    main()
