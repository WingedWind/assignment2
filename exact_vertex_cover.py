"""
Assignment 2 (Part 1) — Exhaustive search for Minimum Vertex Cover.

Problem:
Given an undirected graph G=(V,E), find a minimum-cardinality vertex cover:
C ⊆ V such that for every edge (u,v) ∈ E, u ∈ C or v ∈ C.

This file provides:
- input/output parser
- brute-force optimal solver (exhaustive over all subsets)
- checker

Complexity (worst-case):
Let n = |V|, m = |E|.
We iterate over all 2^n subsets; for each subset we verify coverage in O(m).
Total time: Θ(2^n * m). Space: Θ(n + m) to store the graph and candidate set.

Basic operation:
"Is this edge covered by the candidate set?" (membership checks for u or v).
"""

from __future__ import annotations
from dataclasses import dataclass
from typing import List, Tuple, Set, Optional
import sys
import itertools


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
        edges.append((u, v))
    return Graph(n=n, edges=edges)


def is_vertex_cover(g: Graph, cover: Set[int]) -> bool:
    for u, v in g.edges:
        if u not in cover and v not in cover:
            return False
    return True


def min_vertex_cover_bruteforce(g: Graph) -> Set[int]:
    V = list(range(g.n))
    for k in range(g.n + 1):
        for comb in itertools.combinations(V, k):
            C = set(comb)
            if is_vertex_cover(g, C):
                return C
    return set(V)


def solve_io() -> None:
    g = parse_stdin()
    C = min_vertex_cover_bruteforce(g)
    out = sorted([v + 1 for v in C])
    sys.stdout.write(str(len(out)) + "\n")
    if out:
        sys.stdout.write(" ".join(map(str, out)) + "\n")


def _self_test() -> None:
    g = Graph(3, [(0,1),(1,2),(0,2)])
    C = min_vertex_cover_bruteforce(g)
    assert is_vertex_cover(g, C)
    assert len(C) == 2

    g = Graph(3, [(0,1),(1,2)])
    C = min_vertex_cover_bruteforce(g)
    assert is_vertex_cover(g, C)
    assert len(C) == 1 and 1 in C

    g = Graph(5, [])
    C = min_vertex_cover_bruteforce(g)
    assert len(C) == 0


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--self-test":
        _self_test()
        print("OK")
    else:
        solve_io()
