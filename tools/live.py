#!/usr/bin/env python3
"""
Interactive, invisible PCSX2 session: keeps the emulator open and runs steps (tools/run.py's) sent one at a
time, so a menu path can be found by looking at each screen before the next press.

  python -X utf8 -I tools/live.py OUTDIR [--image ISO] [--state SLOT]     (start it in the background)

Then append lines of steps to OUTDIR/cmd.txt (e.g. "press:Circle wait:3 shot:x"); each line is run once,
and OUTDIR/done.txt gets the line's number when it has finished. The line "quit" closes PCSX2.
Also: heap (prints tools/heapcheck.py's report for the live memory).
"""
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "ps2"))
import pcsx2_ctl  # noqa: E402
import run  # noqa: E402


def main(argv):
    sys.stdout.reconfigure(line_buffering=True)
    out = argv[0]
    image = argv[argv.index("--image") + 1] if "--image" in argv else run.ORIGINAL
    state = argv[argv.index("--state") + 1] if "--state" in argv else None
    os.makedirs(out, exist_ok=True)
    cmd, done = os.path.join(out, "cmd.txt"), os.path.join(out, "done.txt")
    open(cmd, "w").close()
    open(done, "w").close()
    p = pcsx2_ctl.Pcsx2(image)
    t0, watched, n = time.time(), {}, 0
    try:
        p.wait_ready()
        if state is not None:
            p.load_state(int(state))
        print("ready", flush=True)
        while True:
            lines = open(cmd, encoding="utf-8").read().splitlines()
            if len(lines) <= n:
                time.sleep(0.3)
                continue
            line = lines[n].strip()
            n += 1
            if line == "quit":
                break
            for st in line.split():
                if st == "heap":
                    import heapcheck
                    path = os.path.join(out, "live.ee")
                    run.dump_ee(p, path)
                    heapcheck.main([path])
                    os.remove(path)
                else:
                    run.step(p, out, st, t0, watched)
            with open(done, "a") as f:
                f.write("%d\n" % n)
    finally:
        p.stop()


if __name__ == "__main__":
    main(sys.argv[1:])
