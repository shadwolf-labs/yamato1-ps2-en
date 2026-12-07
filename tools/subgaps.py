#!/usr/bin/env python3
"""Find speech in the movies that has no subtitle.

Reads Whisper word-level transcripts (JSON, vocals isolated first) in work/audio/gap/MOVIE.json and the
subtitles in script/movies.json; prints every run of recognised words that no subtitle covers (with a margin),
grouped into phrases. SCEN_OP is the theme song (not subtitled, user's decision) and is skipped.

  python -X utf8 -I tools/subgaps.py [MARGIN]          (default margin 0.4 s)
"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GAP = os.path.join(ROOT, "work", "audio", "gap")
SKIP = {"SCEN_OP"}


def tsec(v):
    if isinstance(v, str):
        m, s = v.split(":")
        return int(m) * 60 + float(s)
    return float(v)


def main(argv):
    margin = float(argv[0]) if argv else 0.4
    subs = json.load(open(os.path.join(ROOT, "script", "movies.json"), encoding="utf-8"))
    for f in sorted(os.listdir(GAP)):
        if not f.endswith(".json"):
            continue
        movie = f[:-5]
        if movie in SKIP:
            continue
        spans = [(tsec(s[0]) - margin, tsec(s[1]) + margin) for s in subs.get(movie, [])]
        d = json.load(open(os.path.join(GAP, f), encoding="utf-8"))
        words = [w for seg in d["segments"] for w in seg.get("words", [])]
        free = [w for w in words if not any(a <= (w["start"] + w["end"]) / 2 <= b for a, b in spans)]
        groups = []
        for w in free:
            if groups and w["start"] - groups[-1][-1]["end"] < 1.0:
                groups[-1].append(w)
            else:
                groups.append([w])
        for g in groups:
            text = "".join(w["word"] for w in g).strip()
            prob = min(w.get("probability", 1) for w in g)
            print("%-8s %7.2f %7.2f  p%.2f  %s" % (movie, g[0]["start"], g[-1]["end"], prob, text))


if __name__ == "__main__":
    main(sys.argv[1:])
