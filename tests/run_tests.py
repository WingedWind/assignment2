#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import subprocess
import sys
import time
from pathlib import Path
from typing import List, Tuple, Set

ROOT = Path(__file__).resolve().parents[1]
TESTS_DIR = Path(__file__).resolve().parent

EXACT = ROOT / "exact_vertex_cover.py"
APPROX = ROOT / "approx_vertex_cover.py"

DEFAULT_MANIFEST = "manifest.json"


def parse_graph(inp: str) -> tuple[int, List[Tuple[int, int]]]:
    toks = inp.strip().split()
    if not toks:
        raise ValueError("empty test input")

    it = iter(toks)
    n = int(next(it))
    m = int(next(it))

    raw: List[Tuple[int, int]] = []
    mins: List[int] = []
    maxs: List[int] = []

    for _ in range(m):
        u = int(next(it))
        v = int(next(it))
        raw.append((u, v))
        mins.append(min(u, v))
        maxs.append(max(u, v))

    if m == 0:
        return n, []

    one_based = (min(mins) >= 1 and max(maxs) <= n)

    edges: List[Tuple[int, int]] = []
    for u, v in raw:
        if one_based:
            u -= 1
            v -= 1
        if not (0 <= u < n and 0 <= v < n):
            raise ValueError(f"vertex out of range after normalization: {(u, v)}")
        edges.append((u, v))

    return n, edges


def parse_solution(out: str, n: int) -> Set[int]:
    lines = [ln.strip() for ln in out.splitlines() if ln.strip()]
    if not lines:
        raise ValueError("empty solver output")

    k = int(lines[0])

    if k == 0:
        if len(lines) > 1:
            raise ValueError("k=0 but vertex list present")
        return set()

    if len(lines) < 2:
        raise ValueError("k>0 but no vertex list")

    verts = list(map(int, lines[1].split()))
    if len(verts) != k:
        raise ValueError(f"k={k}, but {len(verts)} vertices printed")

    res: Set[int] = set()
    for v in verts:
        if not (1 <= v <= n):
            raise ValueError(f"vertex {v} out of range 1..{n}")
        res.add(v - 1)

    if len(res) != k:
        raise ValueError("duplicate vertices in output")

    return res


def is_vertex_cover(edges: List[Tuple[int, int]], cover: Set[int]) -> bool:
    for u, v in edges:
        if u not in cover and v not in cover:
            return False
    return True


def run_solver(pyfile: Path, inp: str, timeout_s: int) -> tuple[str, float]:
    t0 = time.perf_counter()
    p = subprocess.run(
        [sys.executable, str(pyfile)],
        input=inp.encode("utf-8"),
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        cwd=str(ROOT),
        timeout=timeout_s,
    )
    dt = time.perf_counter() - t0
    if p.returncode != 0:
        raise RuntimeError(
            f"{pyfile.name} failed:\n{p.stderr.decode('utf-8', errors='replace')}"
        )
    return p.stdout.decode("utf-8", errors="replace"), dt


def load_manifest(path: Path) -> list[dict]:
    data = json.loads(path.read_text(encoding="utf-8"))
    for t in data:
        if "file" not in t:
            raise ValueError("manifest entry missing 'file'")
    return data


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--verbose", action="store_true")
    ap.add_argument("--only", type=str, default="", help="run only tests containing substring")
    ap.add_argument("--manifest", type=str, default=DEFAULT_MANIFEST, help="manifest filename inside tests/")
    ap.add_argument("--timeout-exact", type=int, default=10, help="seconds per exact run")
    ap.add_argument("--timeout-approx", type=int, default=10, help="seconds per approx run")
    args = ap.parse_args()

    manifest_path = TESTS_DIR / args.manifest
    if not manifest_path.exists():
        raise SystemExit(f"Manifest not found: {manifest_path}")

    manifest = load_manifest(manifest_path)

    total = 0
    passed = 0

    for t in manifest:
        name = f"{t['name']}[{t.get('variant','')}]"
        if args.only and args.only not in name:
            continue

        total += 1

        inp_path = TESTS_DIR / t["file"]
        inp = inp_path.read_text(encoding="utf-8")
        n, edges = parse_graph(inp)

        approx_only = bool(t.get("approx_only", False))

        try:
            sol_exact = None
            t_exact = None

            if not approx_only:
                out_exact, t_exact = run_solver(EXACT, inp, timeout_s=args.timeout_exact)
                sol_exact = parse_solution(out_exact, n)
                if not is_vertex_cover(edges, sol_exact):
                    raise AssertionError("exact returned non-cover")

                if "expected_opt_size" in t:
                    exp = int(t["expected_opt_size"])
                    if len(sol_exact) != exp:
                        raise AssertionError(f"expected OPT={exp}, got {len(sol_exact)}")

                if "expected_opt_contains_any_1based" in t:
                    required = {int(x) - 1 for x in t["expected_opt_contains_any_1based"]}
                    if required and not (sol_exact & required):
                        raise AssertionError(
                            f"exact must contain one of {[x+1 for x in required]}"
                        )

            out_ap, t_ap = run_solver(APPROX, inp, timeout_s=args.timeout_approx)
            sol_ap = parse_solution(out_ap, n)
            if not is_vertex_cover(edges, sol_ap):
                raise AssertionError("approx returned non-cover")

            if sol_exact is not None:
                if len(sol_exact) == 0:
                    if len(sol_ap) != 0:
                        raise AssertionError("OPT=0 but approx non-empty")
                else:
                    if len(sol_ap) > 2 * len(sol_exact):
                        raise AssertionError("approx violates 2-approx bound")

            passed += 1
            if args.verbose:
                if approx_only:
                    print(f"{name}: APPROX={len(sol_ap)} (approx-only), t_ap={t_ap:.4f}s, n={n}, m={len(edges)}")
                else:
                    print(f"{name}: OPT={len(sol_exact)}, APPROX={len(sol_ap)}, t_exact={t_exact:.4f}s, t_ap={t_ap:.4f}s")

        except Exception as e:
            print(f"{name} FAILED: {e}")
            if args.verbose:
                print(f"Input file: {inp_path} (n={n}, m={len(edges)})")

    print(f"\nResult: {passed}/{total} tests passed")
    return 0 if passed == total else 1


if __name__ == "__main__":
    raise SystemExit(main())
