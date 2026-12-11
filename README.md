# Minimum Spanning Tree Blitz — Fastest Solver

[![make.fun](https://make.fun/badge/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa.svg)](https://make.fun/c/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa)
[![rank](https://make.fun/badge/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa/Kopler12/kopler-mst-blitz/rank.svg)](https://make.fun/c/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa)
[![reward](https://make.fun/badge/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa/Kopler12/kopler-mst-blitz/reward.svg)](https://make.fun/c/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa)

Entry for the make.fun bounty
[Minimum Spanning Tree Blitz: Fastest Solver Wins](https://make.fun/c/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa).

`main.py` (Python 3.13, standard library only) reads the single graph file
`/input/<id>.in` — first line `n m`, then `m` lines `u v w` with vertices
numbered `0..n-1` and `0 <= w < 2^62` — and writes one line to
`/output/<id>.out`: the total weight of a minimum spanning tree, or `-1`
when the graph is not connected. Loops and multi-edges are handled, and the
answer is an exact Python integer (it may exceed 2^63; no floats anywhere).

## Algorithm

Kruskal with union-find (path halving + union by size), tuned for CPython:

- **Header shortcuts first.** `n == 1` answers `0` and `m < n - 1` answers
  `-1` after reading only the first line — the body is never parsed.
- **C-speed parsing.** The format is strict (plain decimals, one space
  between numbers, LF endings), so translating space/LF to commas turns the
  whole file into a JSON array. It is parsed with `_json.make_scanner` —
  the same C scanner behind `json.loads`, minus the `json` package import
  cost (~16 ms locally). A `map(int, data.split())` fallback covers
  non-CPython runtimes.
- **Index sort, no edge tuples.** Edges are ordered by
  `sorted(range(m), key=weights.__getitem__)`, so the C sort compares bare
  weight ints. When weights are small or equal the keys are tiny and
  Timsort's run detection makes the sort near-linear. The scan loop then
  walks the permutation with inlined union-find, skips loops, and stops as
  soon as `n - 1` edges are taken.
- **Dense graphs take a heap path.** When `m > 20n`, each edge is packed
  into a single int (`w<<32 | u<<16 | v`), heapified in C, and only the
  lightest edges are popped until the tree is complete — no full sort of
  mostly-irrelevant edges.

## Variants measured and rejected

All variants were timed on the practice example (17,600 vertices /
50,600 edges) plus synthetic 50,000/100,000 graphs (huge random weights,
weights 1–3, disconnected, equal weights, half loops), a 2,000/100,000
dense graph, a bare tree, and ratio-5/ratio-10 graphs. In-process minima
on a shared 1.5-CPU VM (Python 3.12; the grader runs 3.13), practice /
big-huge / big-small-weights / disconnected / dense:

| variant | practice | big-huge | small-w | disconn. | dense |
|---|---|---|---|---|---|
| **chosen: `_json` scan + index sort** | **79 ms** | **196 ms** | **103 ms** | 203 ms | 111 ms |
| `_json` scan + packed-int sort | 98 ms | 201 ms | 166 ms | **191 ms** | 132 ms |
| `_json` scan + packed-int heap | 118 ms | 273 ms | 215 ms | 249 ms | **99 ms** |
| `_json` scan + `(u,v,w)` tuples, key sort | 87 ms | 207 ms | 114 ms | 210 ms | 132 ms |
| `map(int, split)` + packed-int sort | 105 ms | 235 ms | 187 ms | 262 ms | 173 ms |
| `map(int, split)` + `(w,u,v)` tuple sort | 115 ms | 284 ms | 228 ms | 288 ms | 263 ms |
| `eval` of comma-translated input | 509 ms | — | — | — | — |

Parsing alone on the big-huge graph: `_json` scanner ≈ 40 ms vs
`json.loads` ≈ 46 ms (plus ~16 ms import) vs `map(int, data.split())`
≈ 77 ms. The heap path is used only for `m > 20n`, where it won the dense
case; at ratio 10 it already lost to the index sort. Union-find with
`array('i')` parents and a rank-`bytearray` variant were also measured and
were slower than plain lists with union by size.

End-to-end (interpreter start included, same VM): practice ≈ 134 ms,
50k/100k huge weights ≈ 266 ms, weights 1–3 ≈ 169 ms, disconnected
≈ 264 ms, dense 2k/100k ≈ 161 ms — comfortably inside the 1.05–1.28 s
per-test caps.

## Correctness

- All 7 public examples match exactly, including the practice answer
  `16852277187083699135348` (> 2^63).
- 300 random small graphs (n ≤ 40; zero/small/equal/huge weights, loops,
  multi-edges, disconnected) and 30 random dense graphs (exercising the
  heap path) were checked against an independent Prim implementation:
  all matched.

## License

MIT — see [LICENSE](LICENSE).
