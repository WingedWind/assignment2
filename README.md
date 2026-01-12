# Assignment 2 — Approximation of NP-hard problem solutions
This repo solves **Minimum Vertex Cover**.

## Files
- `exact_vertex_cover.py` — Part 1 exhaustive solver (2^n subsets) + checker + IO
- `approx_vertex_cover.py` — Part 2 2-approximation (maximal matching)
- `branch_and_bound_vc.py` — stronger exact solver used for comparison (exact + pruning)
- `benchmark.py` — generate validation set + measure runtimes and ratios
- `plot_results.py` — build figures for the report PDFs
- `part1_report.pdf`, `part2_report.pdf` — submission-ready PDFs

## Input format (for solvers)
```
n m
u1 v1
...
um vm
```
Vertices can be 0-based or 1-based. Output lists vertices as **1-based** indices.

## Quick run
```bash
python exact_vertex_cover.py --self-test
python approx_vertex_cover.py --self-test

python benchmark.py --seed 0 --out results.json --n-min 8 --n-max 22 --trials 20 --p 0.3
python plot_results.py --in results.json --prefix fig
```
