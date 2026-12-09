"""64-Maze Blitz solver: bit-parallel (bitset) BFS.

Reads a batch of mazes from /input/<id>.in and writes one shortest-path
length per maze to /output/<id>.out.  Pure Python 3.13 stdlib.

Method: a whole maze is ONE Python int.  Cell p = row*C + col (row-major,
first cell = most significant bit) is bit (total-1-p) of the open-cell
mask.  A BFS frontier is one int, so a whole layer expands with a few
big-int shifts / ORs / ANDs -- no per-cell Python work at all:

    next = (((F << 1) & ~LASTCOL) | ((F >> 1) & ~FIRSTCOL)
            | (F << C) | (F >> C)) & avail

Left/right shifts are masked so no bit wraps to the next row (a left
shift can only land on col C-1 by wrapping, a right shift only on col 0,
so those columns are cleared).  Up/down shifts overflow past the grid
and are cleared by the open mask.  `avail` is the unvisited open set,
shrunk by XOR as the frontier is consumed.  The first layer that
contains 'E' is the shortest distance; an empty frontier means -1.
"""

import os
import sys

# '#' -> '0', every other byte -> '1', so a row becomes a '0'/'1' string
# that int(..., 2) turns into an open-cell bitmask.
_TRANS = bytes(48 if c == 35 else 49 for c in range(256))


def solve_maze(rows, r, c, sr, sc, er, ec):
    total = r * c
    open_ = int(b"".join(row.translate(_TRANS) for row in rows), 2)
    firstcol = int((b"1" + b"0" * (c - 1)) * r, 2)
    lastcol = int((b"0" * (c - 1) + b"1") * r, 2)
    ebit = 1 << (total - 1 - (er * c + ec))
    f = 1 << (total - 1 - (sr * c + sc))
    avail = open_ ^ f
    nfirst = ~firstcol
    nlast = ~lastcol
    dist = 0
    while True:
        dist += 1
        nf = (((f << 1) & nlast) | ((f >> 1) & nfirst) |
              (f << c) | (f >> c)) & avail
        if nf & ebit:
            return dist
        if not nf:
            return -1
        avail ^= nf
        f = nf


def main(argv):
    if len(argv) >= 3:
        in_path, out_path = argv[1], argv[2]
    else:
        names = os.listdir("/input")
        in_path = os.path.join("/input", names[0])
        stem = names[0].rsplit(".", 1)[0]
        out_path = os.path.join("/output", stem + ".out")
    with open(in_path, "rb") as fh:
        toks = fh.read().split()
    t = int(toks[0])
    i = 1
    out = []
    for _ in range(t):
        r = int(toks[i])
        c = int(toks[i + 1])
        i += 2
        rows = toks[i:i + r]
        i += r
        sr = sc = er = ec = -1
        for k, row in enumerate(rows):
            j = row.find(b"S")
            if j >= 0:
                sr, sc = k, j
            j = row.find(b"E")
            if j >= 0:
                er, ec = k, j
        out.append(str(solve_maze(rows, r, c, sr, sc, er, ec)))
    data = ("\n".join(out) + "\n").encode()
    with open(out_path, "wb") as fh:
        fh.write(data)


if __name__ == "__main__":
    main(sys.argv)
