"""Minimum Spanning Tree Blitz - fastest solver.

Reads the single graph file /input/<id>.in and writes the total weight of a
minimum spanning tree (or -1 when disconnected) to /output/<id>.out.

Vertices are numbered 0..n-1, weights satisfy 0 <= w < 2^62, loops and
multi-edges may occur, and the answer may exceed 2^63 (exact Python ints
throughout, never floats).

Speed notes (measured, see README):
  * The input format is strict: plain decimal integers separated by one
    space, LF line endings.  Translating space/LF to commas turns the file
    into a JSON array, which CPython's C scanner (_json.make_scanner, the
    engine behind json.loads without the json package import cost) parses
    far faster than map(int, data.split()).
  * Kruskal: edges are ordered with sorted(range(m), key=weights.__getitem__)
    so the C sort compares bare weight ints (tiny keys when weights are
    small or equal, which Timsort exploits) and no edge tuples are built.
  * Union-find with path halving + union by size, inlined in the scan loop,
    with early exit once n-1 edges are taken and loops skipped.
  * Very dense graphs (m > 20n) instead pack each edge into one int
    (w<<32 | u<<16 | v) and heapify: only the lightest edges are popped
    until the tree is complete, avoiding a full sort.
  * Header shortcuts: n == 1 answers 0 and m < n-1 answers -1 without
    parsing the body at all.
"""

# I went with Kruskal over Prim because edge ordering dominates the runtime here, and sorting bare integers lets the interpreter do that heavy lifting in C instead of me walking adjacency lists in Python.
from os import listdir


class _ScannerContext:
    """Attribute bundle _json.make_scanner expects (json.decoder's shape)."""

    object_hook = None
    parse_int = int
    parse_float = float
    parse_constant = int
    strict = True
    object_pairs_hook = None
    memo = {}


_TRANSLATE = bytes.maketrans(b" \n", b",,")


def solve():
    name = listdir("/input")[0]
    with open("/input/" + name, "rb") as fh:
        data = fh.read()

    nl = data.find(b"\n")
    n, m = map(int, data[:nl].split())

    if n == 1:
        answer = 0
    elif m < n - 1:
        answer = -1
    else:
        try:
            from _json import make_scanner

            nums = make_scanner(_ScannerContext())(
                "[" + data[:-1].translate(_TRANSLATE).decode() + "]", 0
            )[0]
        except ImportError:  # pragma: no cover - non-CPython fallback
            nums = list(map(int, data.split()))

        parent = list(range(n))
        size = [1] * n
        total = 0
        taken = 0
        need = n - 1
        answer = -1

        if m > 20 * n:
            # Dense: heapify packed edges, pop only until connected.
            from heapq import heapify, heappop

            it = iter(nums[2:])
            edges = [(w << 32) | (u << 16) | v for u, v, w in zip(it, it, it)]
            del nums
            heapify(edges)
            pop = heappop
            while edges:
                e = pop(edges)
                u = (e >> 16) & 65535
                v = e & 65535
                if u == v:
                    continue
                ru = u
                while parent[ru] != ru:
                    parent[ru] = parent[parent[ru]]
                    ru = parent[ru]
                rv = v
                while parent[rv] != rv:
                    parent[rv] = parent[parent[rv]]
                    rv = parent[rv]
                if ru != rv:
                    if size[ru] < size[rv]:
                        ru, rv = rv, ru
                    parent[rv] = ru
                    size[ru] += size[rv]
                    total += e >> 32
                    taken += 1
                    if taken == need:
                        answer = total
                        break
        else:
            us = nums[2::3]
            vs = nums[3::3]
            ws = nums[4::3]
            del nums
            for i in sorted(range(m), key=ws.__getitem__):
                u = us[i]
                v = vs[i]
                if u == v:
                    continue
                ru = u
                while parent[ru] != ru:
                    parent[ru] = parent[parent[ru]]
                    ru = parent[ru]
                rv = v
                while parent[rv] != rv:
                    parent[rv] = parent[parent[rv]]
                    rv = parent[rv]
                if ru != rv:
                    if size[ru] < size[rv]:
                        ru, rv = rv, ru
                    parent[rv] = ru
                    size[ru] += size[rv]
                    total += ws[i]
                    taken += 1
                    if taken == need:
                        answer = total
                        break

    with open("/output/" + name.rsplit(".", 1)[0] + ".out", "w") as fh:
        fh.write(str(answer))
        fh.write("\n")


solve()
