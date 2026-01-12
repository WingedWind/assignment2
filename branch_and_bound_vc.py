"""
Extra: Exact Branch-and-Bound / Search-tree solver for MVC.

This is NOT the Part 1 exhaustive-by-subsets solver; it's a stronger exact solver
to compare against in benchmarks (typical exact strategy for vertex cover).

Idea:
Pick an uncovered edge (u,v). Any vertex cover must include u or v.
Branch:
1) include u, remove all edges incident to u
2) include v, remove all edges incident to v
Keep best (smallest) solution found so far as an upper bound to prune.

Worst-case time is still exponential; on many graphs it is dramatically faster
than enumerating all 2^n subsets.

This solver is used in benchmark.py as a "best-in-class optimal solver" within
this repo (exact + pruning).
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
    raw = []
    mins = []
    maxs = []
    for _ in range(m):
        u = int(next(it)); v = int(next(it))
        raw.append((u, v))
        mins.append(min(u,v)); maxs.append(max(u,v))
    if m == 0:
        return Graph(n=n, edges=[])
    one_based = (min(mins) >= 1 and max(maxs) <= n)
    edges = []
    for u, v in raw:
        if one_based:
            u -= 1; v -= 1
        edges.append((u, v))
    return Graph(n=n, edges=edges)


def min_vertex_cover_branch_and_bound(g: Graph) -> Set[int]:
    adj = [set() for _ in range(g.n)]
    for u, v in g.edges:
        adj[u].add(v)
        adj[v].add(u)

    best: Set[int] = set(range(g.n))

    def pick_edge() -> tuple[int,int] | None:
        for u in range(g.n):
            if adj[u]:
                v = next(iter(adj[u]))
                return u, v
        return None

    def remove_vertex(u: int) -> List[Tuple[int,int]]:
        removed = []
        for v in list(adj[u]):
            adj[v].remove(u)
            removed.append((u, v))
        adj[u].clear()
        return removed

    def undo(removed: List[Tuple[int,int]]) -> None:
        for u, v in removed:
            adj[u].add(v)
            adj[v].add(u)

    def dfs(current: Set[int]) -> None:
        nonlocal best
        if len(current) >= len(best):
            return
        e = pick_edge()
        if e is None:
            best = set(current)
            return
        u, v = e

        removed_u = remove_vertex(u)
        current.add(u)
        dfs(current)
        current.remove(u)
        undo(removed_u)

        removed_v = remove_vertex(v)
        current.add(v)
        dfs(current)
        current.remove(v)
        undo(removed_v)

    dfs(set())
    return best


def solve_io() -> None:
    g = parse_stdin()
    C = min_vertex_cover_branch_and_bound(g)
    out = sorted([v + 1 for v in C])
    sys.stdout.write(str(len(out)) + "\n")
    if out:
        sys.stdout.write(" ".join(map(str, out)) + "\n")


if __name__ == "__main__":
    solve_io()
