"""Standalone TSPLIB benchmark for 2-Hop Local YaoConeGraft.

Compares Plain 2D Delaunay vs. Delaunay + 2-Hop Local YaoConeGraft (110 deg & 95 deg)
on the official TSPLIB95 instances in data/.
"""

from __future__ import annotations

import time
from pathlib import Path
from typing import List, Set, Tuple

from yaoconegraft import Edge, Point2D, delaunay_triangulation_2d, norm_edge, yao_cone_graft


def parse_tsp(path: Path) -> List[Point2D]:
    pts: List[Point2D] = []
    in_coords = False
    for line in path.read_text(encoding="utf-8", errors="ignore").splitlines():
        s = line.strip()
        if not s or s == "EOF":
            break
        if s.startswith("NODE_COORD_SECTION"):
            in_coords = True
            continue
        if in_coords:
            parts = s.split()
            if len(parts) >= 3:
                pts.append((float(parts[1]), float(parts[2])))
    return pts


def parse_opt_tour(path: Path) -> Set[Edge]:
    order: List[int] = []
    in_tour = False
    for line in path.read_text(encoding="utf-8", errors="ignore").splitlines():
        s = line.strip()
        if not s or s == "EOF":
            break
        if s.startswith("TOUR_SECTION"):
            in_tour = True
            continue
        if in_tour:
            for tok in s.split():
                v = int(tok)
                if v <= 0:
                    in_tour = False
                    break
                order.append(v - 1)
    edges: Set[Edge] = set()
    n = len(order)
    for i in range(n):
        edges.add(norm_edge(order[i], order[(i + 1) % n]))
    return edges


def main() -> None:
    data_dir = Path(__file__).parent / "data"
    tsp_files = sorted(data_dir.glob("*.tsp"))
    print(f"{'Instance':12s} | {'n':>4s} | {'DT deg':>6s} | {'DT miss':>7s} | {'Yao110 deg':>10s} | {'Yao110 miss':>11s} | {'Yao95 miss':>10s} | {'Yao ms':>7s}")
    print("-" * 88)

    tot_edges = 0
    tot_dt_miss = 0
    tot_y110_miss = 0
    tot_y95_miss = 0

    for tsp_path in tsp_files:
        tour_path = tsp_path.with_suffix(".opt.tour")
        if not tour_path.exists():
            continue
        pts = parse_tsp(tsp_path)
        opt_edges = parse_opt_tour(tour_path)
        n = len(pts)

        dt = delaunay_triangulation_2d(pts)
        t0 = time.perf_counter()
        add_110 = yao_cone_graft(pts, dt, wedge_deg=110.0)
        ms_110 = (time.perf_counter() - t0) * 1000.0
        add_95 = yao_cone_graft(pts, dt, wedge_deg=95.0)

        g110 = dt | add_110
        g95 = dt | add_95

        m_dt = len(opt_edges - dt)
        m_110 = len(opt_edges - g110)
        m_95 = len(opt_edges - g95)

        tot_edges += len(opt_edges)
        tot_dt_miss += m_dt
        tot_y110_miss += m_110
        tot_y95_miss += m_95

        print(
            f"{tsp_path.stem:12s} | {n:4d} | {2*len(dt)/n:6.2f} | {m_dt:7d} | "
            f"{2*len(g110)/n:10.2f} | {m_110:11d} | {m_95:10d} | {ms_110:7.1f}"
        )

    print("-" * 88)
    print(
        f"{'TOTAL':12s} | {tot_edges:4d} |        | {tot_dt_miss:7d} |            | "
        f"{tot_y110_miss:11d} | {tot_y95_miss:10d} |"
    )


if __name__ == "__main__":
    main()
