# Shortest Path Blitz — packed-integer Dijkstra

[![make.fun · u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6.svg)](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)
[![rank](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/C-kamei/makefun-shortest-path/rank.svg)](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)
[![reward](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/C-kamei/makefun-shortest-path/reward.svg)](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)

An original Python solver for the make.fun competition
`u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6`: exact
single-source shortest paths on large sparse directed graphs with
non-negative integer weights up to 10^12, answering every query in
order, `-1` when unreachable.

## How it works

- **Group by source.** Queries sharing a source share one Dijkstra
  run; the run stops once every target asked from that source is
  settled, unless the targets cover more than a quarter of the graph
  (then the membership check costs more than the early stop saves).
- **Packed integers.** Edges are stored as `(target << 40) | weight`
  and heap entries as `(distance << shift) | node`, avoiding tuple
  allocation in the hot loop.
- **Dial's algorithm for small weights.** When every weight is at
  most 128, a circular bucket queue replaces the binary heap.
- **Many sources.** With more than 20 distinct sources, distances
  live in a timestamped array instead of a fresh list per source.

## Measured (local Python 3.12, in-process, min of 7)

| case | baseline tuple Dijkstra | this solver |
| --- | ---: | ---: |
| kit practice (13,003 nodes, 27,207 edges, 10,000 queries) | ~110 ms | ~97 ms |
| random sparse (15,000 / 30,000 / 15,000) | ~104 ms | ~86 ms |
| many small graphs (291 sources) | ~118 ms | ~94 ms |
| small weights 0–2 plus shortcuts to 64 | ~87 ms | ~77 ms |
| wide fan-out (21,003 / 52,120) | ~126 ms | ~104 ms |

All four public examples match the reference outputs exactly, and
350 randomized cases agree with a naive per-source Dijkstra.

A later round replaced index-arithmetic parsing with a self-zipped
iterator over the flat integer list (edge loop 12.6ms -> 10.5ms on the
practice case), hoisted the heap functions and weight mask into local
bindings, and removed the modulo from Dial bucket indexing. Practice
then measured ~95ms (min of 5, local Python 3.12) against ~101ms
before, with all examples and 300 further randomized cases (including
zero, small, boundary 128/129 and 10^12 weights, and the many-source
branch) still matching.

## Run it

```sh
mkdir -p in out && cp <case>.in in/
MAKEFUN_INPUT_DIR=in MAKEFUN_OUTPUT_DIR=out python3 main.py
cat out/<case>.out
```

In grading it reads the single file in `/input` and writes the
matching file in `/output`. Standard library only, no network.

## Files

- `main.py` — the whole entry.
- `LICENSE` — MIT.
- `README.md` — this file.

## Originality

Written from the competition brief. Dijkstra's algorithm and Dial's
bucket variant are textbook methods; no kit or third-party solver
code was copied.
