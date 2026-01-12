"""
Benchmarking infrastructure for Assignment 2 (MVC).

Creates a validation set of random graphs, solves them with:
- brute-force (exact, 2^n subsets)
- branch-and-bound (exact, pruning)
- 2-approx maximal matching algorithm

Records runtimes and approximation ratios (|C_approx| / |C_opt|).

Usage:
python benchmark.py --seed 0 --out results.json --n-min 8 --n-max 22 --trials 20 --p 0.3
"""

from __future__ import annotations
import argparse
import json
import random
import time
from typing import List, Tuple, Dict, Any

from exact_vertex_cover import Graph as G1, min_vertex_cover_bruteforce, is_vertex_cover
from branch_and_bound_vc import Graph as G2, min_vertex_cover_branch_and_bound
from approx_vertex_cover import Graph as G3, approx_vertex_cover_2


def gen_erdos_renyi(n: int, p: float, rng: random.Random) -> List[Tuple[int,int]]:
    edges = []
    for i in range(n):
        for j in range(i+1, n):
            if rng.random() < p:
                edges.append((i, j))
    return edges


def time_call(fn, *args):
    t0 = time.perf_counter()
    res = fn(*args)
    t1 = time.perf_counter()
    return res, (t1 - t0)


def run_once(n: int, p: float, rng: random.Random) -> Dict[str, Any]:
    edges = gen_erdos_renyi(n, p, rng)
    g1 = G1(n, edges)
    g2 = G2(n, edges)
    g3 = G3(n, edges)

    opt_bf, t_bf = time_call(min_vertex_cover_bruteforce, g1)
    assert is_vertex_cover(g1, opt_bf)

    opt_bb, t_bb = time_call(min_vertex_cover_branch_and_bound, g2)
    assert len(opt_bb) == len(opt_bf)

    approx, t_ap = time_call(approx_vertex_cover_2, g3)
    opt_size = len(opt_bf)
    ratio = 1.0 if opt_size == 0 else (len(approx) / opt_size)
    return {
        "n": n, "p": p, "m": len(edges),
        "opt_size": opt_size,
        "approx_size": len(approx),
        "ratio": ratio,
        "t_bruteforce": t_bf,
        "t_branch_bound": t_bb,
        "t_approx": t_ap,
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--out", type=str, default="results.json")
    ap.add_argument("--n-min", type=int, default=8)
    ap.add_argument("--n-max", type=int, default=22)
    ap.add_argument("--trials", type=int, default=20)
    ap.add_argument("--p", type=float, default=0.3)
    args = ap.parse_args()

    rng = random.Random(args.seed)
    rows = []
    for n in range(args.n_min, args.n_max + 1):
        for _ in range(args.trials):
            rows.append(run_once(n, args.p, rng))

    out = {
        "meta": vars(args),
        "rows": rows,
    }
    with open(args.out, "w", encoding="utf-8") as f:
        json.dump(out, f, indent=2)
    print(f"Wrote {args.out} with {len(rows)} rows")


if __name__ == "__main__":
    main()
