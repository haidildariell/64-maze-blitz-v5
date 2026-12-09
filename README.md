# 64-Maze Blitz — Fastest Python Solver

Exact shortest-path solver (4-directional BFS) for batches of mazes, written
in pure-stdlib Python. One Python `int` holds the whole maze (one bit per
cell, one padding bit per row so horizontal shifts never wrap), so a whole
BFS layer is a handful of big-int shifts / ORs / ANDs executed in C — the
cost is per layer, not per cell. Cheap exact exits (adjacent S/E, boxed-in
S/E, wall-free maze) are answered straight from the raw bytes.

[![Bounty](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
[![Rank](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/haidildariell/64-maze-blitz-v5/rank.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
[![Reward](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/haidildariell/64-maze-blitz-v5/reward.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)

Bounty: https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142

## How it works

- Input: `/input/<id>.in` — `T` mazes, each `R C` then `R` rows of `.`, `#`,
  `S`, `E`. Output: `/output/<id>.out`, one shortest distance per maze
  (fewest 4-dir steps S to E), or `-1` if unreachable.
- Parse: rows are translated (`.SE` -> `1`, `#` -> `0`) and read as one
  binary integer, MSB-first, with a `0` padding bit at the start of each
  row. The open-cell mask, the unvisited set, and the frontier are all
  big ints.
- BFS layer: `nxt = ((f>>1)|(f<<1)|(f>>w)|(f<<w)) & rem`, where `w = C+1`
  is the padded stride. If the exit bit is in `nxt`, the distance is the
  current layer. Otherwise the new frontier is removed from `rem` and the
  loop continues. Empty frontier means unreachable.
- Deterministic: no randomness, no dict/set iteration order in the result,
  no time or environment dependence — the same input always produces the
  same output bytes.

## Local verification

- All 3 kit examples byte-identical (`ex1-brief`, `ex2-edges`,
  `p1-practice`).
- Differential-tested against an independent deque-based BFS on 2.997
  random mazes: 0 mismatches.
- In-process solve time (local VM, best of 5): `ex1-brief` 0,008 ms,
  `ex2-edges` 0,170 ms, `p1-practice` 8,508 ms (40 mazes, 212.393 cells).

## License

MIT — see `LICENSE`.
