"""
Create plots from benchmark results.json and save as PNGs.

Usage:
python plot_results.py --in results.json --prefix fig
"""

from __future__ import annotations
import argparse
import json
from collections import defaultdict
import statistics as stats
import matplotlib.pyplot as plt


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--in", dest="inp", type=str, default="results.json")
    ap.add_argument("--prefix", type=str, default="fig")
    args = ap.parse_args()

    with open(args.inp, "r", encoding="utf-8") as f:
        data = json.load(f)

    rows = data["rows"]
    by_n = defaultdict(list)
    for r in rows:
        by_n[r["n"]].append(r)

    ns = sorted(by_n.keys())
    t_bf = [stats.median([r["t_bruteforce"] for r in by_n[n]]) for n in ns]
    t_bb = [stats.median([r["t_branch_bound"] for r in by_n[n]]) for n in ns]
    t_ap = [stats.median([r["t_approx"] for r in by_n[n]]) for n in ns]
    ratios = [r["ratio"] for r in rows]

    plt.figure()
    plt.plot(ns, t_bf, label="Bruteforce (exact)")
    plt.plot(ns, t_bb, label="Branch-and-Bound (exact)")
    plt.plot(ns, t_ap, label="2-approx")
    plt.yscale("log")
    plt.xlabel("n")
    plt.ylabel("median runtime (s, log scale)")
    plt.title("Runtime vs n (median over trials)")
    plt.legend()
    plt.tight_layout()
    plt.savefig(f"{args.prefix}_runtime.png", dpi=200)

    plt.figure()
    plt.hist(ratios, bins=20)
    plt.xlabel("approx ratio |C|/|OPT|")
    plt.ylabel("count")
    plt.title("Approximation ratio distribution")
    plt.tight_layout()
    plt.savefig(f"{args.prefix}_ratio.png", dpi=200)

    print(f"Saved {args.prefix}_runtime.png and {args.prefix}_ratio.png")


if __name__ == "__main__":
    main()
