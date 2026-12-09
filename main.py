"""64-Maze Blitz solver: exact shortest path (4-dir BFS) for batches of mazes.

Reads the single batch file from /input/<id>.in, writes one answer per maze
to /output/<id>.out.  Pure stdlib, no network, deterministic.

Method: bit-parallel BFS (one Python int per maze, one bit per cell, one
padding bit per row so horizontal shifts never wrap).  One BFS layer is a
handful of big-int shifts / ORs / ANDs executed in C, so the cost is per
layer, not per cell.  Cheap exact exits (adjacent S/E, boxed-in S/E,
wall-free maze) are answered straight from the raw bytes.
"""

import os
import sys

# '.' 'S' 'E' -> open bit '1', '#' -> wall bit '0' (for int(..., 2) parsing).
_TAB = bytes.maketrans(b'.SE#', b'1110')


def _solve_one(r, c, rows):
    """Return the fewest steps from S to E, or -1 if unreachable."""
    raw = b''.join(rows)
    si = raw.find(b'S')
    ei = raw.find(b'E')
    sr, sc = divmod(si, c)
    er, ec = divmod(ei, c)
    man = abs(sr - er) + abs(sc - ec)
    # Cheap exits, straight from the raw bytes (stride c).
    if man == 1:
        return 1
    for p in (si, ei):
        pr, pc = divmod(p, c)
        open_nb = 0
        if pc > 0 and raw[p - 1] != 35:
            open_nb += 1
        if pc < c - 1 and raw[p + 1] != 35:
            open_nb += 1
        if pr > 0 and raw[p - c] != 35:
            open_nb += 1
        if pr < r - 1 and raw[p + c] != 35:
            open_nb += 1
        if open_nb == 0:
            return -1
    if b'#' not in raw:
        return man
    w = c + 1  # stride: one padding bit per row
    bits = b'0' + b'0'.join(row.translate(_TAB) for row in rows)
    opn = int(bits, 2)
    n = r * w
    # Padded bit position of a cell: row * w + col + 1; int bit = n - 1 - pos.
    ps = si + sr + 1
    pe = ei + er + 1
    sbit = 1 << (n - 1 - ps)
    ebit = 1 << (n - 1 - pe)
    rem = opn ^ sbit  # unvisited open cells (S already visited)
    f = sbit
    d = 0
    while f:
        d += 1
        x = (f >> 1) | (f << 1) | (f >> w) | (f << w)
        nxt = x & rem
        if nxt & ebit:
            return d
        rem ^= nxt
        f = nxt
    return -1


def main(argv):
    in_dir = argv[1] if len(argv) > 1 else '/input'
    out_dir = argv[2] if len(argv) > 2 else '/output'
    names = [nm for nm in os.listdir(in_dir) if nm.endswith('.in')]
    if len(names) != 1:
        # Fallback for the brief's sample check: stdin in, stdout out.
        data = sys.stdin.buffer.read()
        lines = data.split(b'\n')
        t = int(lines[0])
        i = 1
        out = []
        for _ in range(t):
            r, c = map(int, lines[i].split())
            i += 1
            out.append(str(_solve_one(r, c, lines[i:i + r])))
            i += r
        sys.stdout.write('\n'.join(out) + '\n')
        return 0
    name = names[0]
    with open(os.path.join(in_dir, name), 'rb') as fh:
        data = fh.read()
    lines = data.split(b'\n')
    t = int(lines[0])
    i = 1
    out = []
    for _ in range(t):
        r, c = map(int, lines[i].split())
        i += 1
        out.append(str(_solve_one(r, c, lines[i:i + r])))
        i += r
    os.makedirs(out_dir, exist_ok=True)
    out_name = name[:-3] + '.out'
    with open(os.path.join(out_dir, out_name), 'wb') as fh:
        fh.write(('\n'.join(out) + '\n').encode())
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
