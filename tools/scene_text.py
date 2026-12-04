#!/usr/bin/env python3
"""
Print the messages of sub-files for translating: key, Japanese, English (if any), in file order.
Messages whose text first appears elsewhere are marked "= key" (translate them there once).
With --json FILE, writes a skeleton script/en/FILE.json with the new keys (existing English kept).

  python -X utf8 -I tools/scene_text.py a00_02_h [a00_03_h ...] [--json NAME]
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from build import CAT, EN, load_en  # noqa: E402

SKIP = {"{L}{1}", "{R}{1}", "{1}", "▶"}


def main(argv):
    out = None
    if "--json" in argv:
        i = argv.index("--json")
        out = argv[i + 1]
        del argv[i:i + 2]
    cat = json.load(open(CAT, encoding="utf-8"))["files"]
    en = load_en()
    skel = {}
    for f in argv:
        name = "dat/%s.dat" % f
        print("##", f)
        for m in cat[name]["messages"]:
            if m["ja"] in SKIP:
                continue
            own = m["key"].startswith(f + ":")
            mark = "" if own else "= "
            print("%s%s\t%s\t%s" % (mark, m["key"], m["ja"], en.get(m["key"], "")))
            if own:
                skel[m["key"]] = en.get(m["key"], "")
    if out:
        path = os.path.join(EN, out + ".json")
        old = json.load(open(path, encoding="utf-8")) if os.path.exists(path) else {"_scene": ""}
        for k, v in skel.items():
            old.setdefault(k, v)
        os.makedirs(EN, exist_ok=True)
        json.dump(old, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print("->", path)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
