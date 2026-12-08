#!/usr/bin/env python3
"""Milestone 12, memory: how much of the game's heap is free in an EE memory dump (tools/run.py dump:NAME).

The game's allocator keeps 0x40-byte headers [next, prev, 0x80000000 | data size (bit 31 = in use), tag] from
the heap start (after our extra program block) to 0x1AFF000 (NOTES.md "Heap"); the last block (next = 0) runs
to the end. The first block is found by trying 16-byte-aligned addresses until a chain walks cleanly. Also reports the letter
cache (144 cells at $295BA0: key, refcount) and the highest address the sbrk pointer ($5EE3CC) reached.

  python -X utf8 -I tools/heapcheck.py DUMP.ee [...]
"""
import struct
import sys

HEAP_END = 0x1F00000            # hard limit (1 MB stack above); the chain ends at the sbrk top
CACHE = 0x295BA0
SBRK = 0x5EE3CC                 # newlib sbrk pointer: top of the heap so far


def u32(m, a):
    return struct.unpack_from("<I", m, a)[0]


def walk(m, start):
    """Follow next pointers from start (header 0x40 bytes: next, prev, 0x80000000 | data size, tag); returns
    [(addr, span, used)] (span = to the next header, or to the heap end for the last), or None."""
    out, a, prev = [], start, 0
    for _ in range(200000):
        nxt, prv, sz = u32(m, a), u32(m, a + 4), u32(m, a + 8)
        size, used = sz & 0x7FFFFFFF, bool(sz & 0x80000000)
        if prv != prev:
            return None
        if nxt == 0:
            out.append((a, max(u32(m, SBRK), a + 0x40 + size) - a, used))
            return out if len(out) > 2 else None
        if nxt < a + 0x40 + size or nxt > HEAP_END:
            return None
        out.append((a, nxt - a, used))
        prev, a = a, nxt
    return None


def heap(m):
    for start in range(0x605D00, 0x700000, 0x10):
        if u32(m, start + 4) != 0 or not (u32(m, start) > start):
            continue
        b = walk(m, start)
        if b:
            return b
    return None


def main(argv):
    for path in argv:
        m = open(path, "rb").read()
        b = heap(m)
        if not b:
            print(path, ": heap chain not found")
            continue
        free = sum(s for _, s, u in b if not u)
        big = max((s for _, s, u in b if not u), default=0)
        used = sum(s for _, s, u in b if u)
        top = sorted((s, a) for a, s, u in b if u)[-3:]
        cells = [struct.unpack_from("<II", m, CACHE + 8 * i) for i in range(144)]
        busy = sum(1 for k, r in cells if r)
        top_ = u32(m, SBRK)
        print("%s: heap 0x%X-0x%X (sbrk), %d blocks; used %.2f MB, free inside %.2f MB (largest %.2f MB), "
              "never claimed up to the limit %.2f MB; "
              "biggest blocks %s; letter cache %d/144 in use"
              % (path, b[0][0], top_, len(b), used / 2**20, free / 2**20, big / 2**20, (HEAP_END - top_) / 2**20,
                 ", ".join("%.2f MB @%X" % (s / 2**20, a) for s, a in reversed(top)), busy))


if __name__ == "__main__":
    main(sys.argv[1:])
