"""
Assignment 2 (Part 2) — 2-approximation for Minimum Vertex Cover (MVC).

Algorithm: Maximal Matching 2-Approx
Maintain a set of uncovered edges. Repeatedly pick any uncovered edge (u,v),
add both u and v to the cover, and remove all edges incident to u or v.
Equivalently, build a maximal matching M by greedy edge picking and output
all endpoints of edges in M.

Guarantee:
Let M be a maximal matching produced by the algorithm.
- The output C contains both endpoints of each edge in M, so |C| = 2|M|.
- Any vertex cover must include at least one endpoint of each edge in M,
  and edges in a matching are disjoint, so OPT >= |M|.
Thus |C| = 2|M| <= 2*OPT (a 2-approximation).

Complexity:
Using adjacency sets and a dynamic uncovered-edge set:
Time O(n + m) for adjacency-list graphs (practically linear),
Space O(n + m).
"""

from __future__ import annotations
from dataclasses import dataclass
from typing import List, Tuple, Set
import sys


@dataclass(frozen=True)
class Graph:
    n: int
    edges: List[Tuple[int, int]]


def parse_stdin() -> Graph:
    data = sys.stdin.read().strip().split()
    if not data:
        raise ValueError("Empty input")
    it = iter(data)
    n = int(next(it))
    m = int(next(it))
    raw_edges = []
    mins = []
    maxs = []
    for _ in range(m):
        u = int(next(it)); v = int(next(it))
        raw_edges.append((u, v))
        mins.append(min(u, v)); maxs.append(max(u, v))
    if m == 0:
        return Graph(n=n, edges=[])

    min_v = min(mins); max_v = max(maxs)
    one_based = (min_v >= 1 and max_v <= n)
    edges = []
    for u, v in raw_edges:
        if one_based:
            u -= 1; v -= 1
        if not (0 <= u < n and 0 <= v < n):
            raise ValueError(f"Vertex out of range after normalization: {(u,v)} for n={n}")
        if u == v:
            edges.append((u, v))
        else:
            edges.append((u, v))
    return Graph(n=n, edges=edges)


def approx_vertex_cover_2(g: Graph) -> Set[int]:
    adj = [set() for _ in range(g.n)]
    for u, v in g.edges:
        adj[u].add(v)
        adj[v].add(u)

    cover: Set[int] = set()
    active = {i for i in range(g.n) if adj[i]}
    while active:
        u = next(iter(active))
        v = next(iter(adj[u]))
        cover.add(u); cover.add(v)

        for x in list(adj[u]):
            adj[x].discard(u)
            if not adj[x]:
                active.discard(x)
        for x in list(adj[v]):
            adj[x].discard(v)
            if not adj[x]:
                active.discard(x)

        adj[u].clear(); adj[v].clear()
        active.discard(u); active.discard(v)

    return cover


def solve_io() -> None:
    g = parse_stdin()
    C = approx_vertex_cover_2(g)
    out = sorted([v + 1 for v in C])
    sys.stdout.write(str(len(out)) + "\n")
    if out:
        sys.stdout.write(" ".join(map(str, out)) + "\n")


def _self_test() -> None:
    g = Graph(3, [(0,1),(1,2),(0,2)])
    C = approx_vertex_cover_2(g)
    assert len(C) == 2

    g = Graph(5, [(0,1),(0,2),(0,3),(0,4)])
    C = approx_vertex_cover_2(g)
    assert len(C) <= 2

    g = Graph(4, [])
    C = approx_vertex_cover_2(g)
    assert len(C) == 0


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--self-test":
        _self_test()
        print("OK")
    else:
        solve_io()
