"""YaoConeGraft: Zero-k-d-Tree 2-Hop Local Empty-Wedge Graph Repair for 2D Euclidean Graphs.

Standalone, zero-dependency Python reference implementation of 2-Hop Local YaoConeGraft.

Algorithm:
  Given 2D points P and a base graph G = (V, E) containing the 2D Delaunay triangulation DT:
    1. For each vertex u, let d_min(u) be its shortest positive Delaunay edge length,
       and collect local Delaunay neighbors within local_mult * d_min(u) (default 3.0).
    2. Sort the polar angles of those local neighbors around u.
    3. For every empty angular wedge between consecutive sorted neighbors of width >= wedge_deg
       (default 110.0 deg), scan ONLY u's 2-hop graph neighborhood in G and graft the closest
       non-adjacent vertex v whose polar angle lies strictly inside that empty wedge.

Complexity: O(n * d^2) with vertex degree cap d, zero k-d tree or spatial index.
"""

from __future__ import annotations

import math
from typing import Dict, Iterable, List, Sequence, Set, Tuple

Point2D = Tuple[float, float]
Edge = Tuple[int, int]


def norm_edge(u: int, v: int) -> Edge:
    return (u, v) if u < v else (v, u)


def _circumcircle_contains(
    ax: float, ay: float,
    bx: float, by: float,
    cx: float, cy: float,
    px: float, py: float,
) -> bool:
    """Return True if point (px, py) lies inside the circumcircle of triangle (a, b, c)."""
    # Ensure CCW orientation
    orient = (bx - ax) * (cy - ay) - (by - ay) * (cx - ax)
    if orient < 0.0:
        bx, by, cx, cy = cx, cy, bx, by
    adx, ady = ax - px, ay - py
    bdx, bdy = bx - px, by - py
    cdx, cdy = cx - px, cy - py
    ab = adx * bdy - ady * bdx
    bc = bdx * cdy - bdy * cdx
    ca = cdx * ady - cdy * adx
    alift = adx * adx + ady * ady
    blift = bdx * bdx + bdy * bdy
    clift = cdx * cdx + cdy * cdy
    return (alift * bc + blift * ca + clift * ab) > 1e-12


def delaunay_triangulation_2d(points: Sequence[Point2D]) -> Set[Edge]:
    """Pure-Python Bowyer-Watson 2D Delaunay triangulation (zero external dependencies)."""
    n = len(points)
    if n < 2:
        return set()
    if n == 2:
        return {(0, 1)}

    xs = [p[0] for p in points]
    ys = [p[1] for p in points]
    min_x, max_x = min(xs), max(xs)
    min_y, max_y = min(ys), max(ys)
    dx = max(max_x - min_x, 1.0)
    dy = max(max_y - min_y, 1.0)
    delta = max(dx, dy) * 20.0
    mid_x = 0.5 * (min_x + max_x)
    mid_y = 0.5 * (min_y + max_y)

    # Super-triangle vertices at indices n, n+1, n+2
    pts = list(points) + [
        (mid_x - 2.0 * delta, mid_y - delta),
        (mid_x, mid_y + 2.0 * delta),
        (mid_x + 2.0 * delta, mid_y - delta),
    ]
    triangles: List[Tuple[int, int, int]] = [(n, n + 1, n + 2)]

    for i in range(n):
        px, py = pts[i]
        bad: List[Tuple[int, int, int]] = []
        good: List[Tuple[int, int, int]] = []
        for tri in triangles:
            a, b, c = tri
            if _circumcircle_contains(
                pts[a][0], pts[a][1],
                pts[b][0], pts[b][1],
                pts[c][0], pts[c][1],
                px, py,
            ):
                bad.append(tri)
            else:
                good.append(tri)

        # Boundary of polygonal hole = edges appearing exactly once among bad triangles
        edge_count: Dict[Edge, int] = {}
        for a, b, c in bad:
            for e in (norm_edge(a, b), norm_edge(b, c), norm_edge(c, a)):
                edge_count[e] = edge_count.get(e, 0) + 1

        for (u, v), cnt in edge_count.items():
            if cnt == 1:
                good.append((u, v, i))
        triangles = good

    edges: Set[Edge] = set()
    for a, b, c in triangles:
        if a < n and b < n:
            edges.add(norm_edge(a, b))
        if b < n and c < n:
            edges.add(norm_edge(b, c))
        if c < n and a < n:
            edges.add(norm_edge(c, a))
    return edges


def _angle_in_wedge(ang: float, start: float, gap: float) -> bool:
    """Return True if polar angle `ang` lies strictly inside (start, start + gap) mod 2*pi."""
    diff = (ang - start) % (2.0 * math.pi)
    return 1e-9 < diff < (gap - 1e-9)


def yao_cone_graft(
    points: Sequence[Point2D],
    base_edges: Iterable[Edge],
    delaunay_edges: Iterable[Edge] | None = None,
    wedge_deg: float = 110.0,
    local_mult: float = 3.0,
    degree_cap: int = 40,
) -> Set[Edge]:
    """Apply 2-Hop Local YaoConeGraft on top of `base_edges` (zero k-d tree).

    Args:
        points: Sequence of (x, y) 2D coordinates.
        base_edges: Undirected edges of the current graph G (e.g. Delaunay or 2-Pass lensGraft).
        delaunay_edges: Optional Delaunay edges used to define local wedges; defaults to base_edges.
        wedge_deg: Minimum empty angular wedge width in degrees (default 110.0; 95.0 for max-recall PCB).
        local_mult: Local Delaunay neighbor radius multiplier relative to d_min(u) (default 3.0).
        degree_cap: Safeguard cap on neighbor list scans for O(n * d^2) worst-case runtime.

    Returns:
        Set of newly grafted undirected edges (disjoint from `base_edges`).
    """
    n = len(points)
    base_set: Set[Edge] = {norm_edge(u, v) for u, v in base_edges if u != v}
    dt_set: Set[Edge] = (
        base_set if delaunay_edges is None
        else {norm_edge(u, v) for u, v in delaunay_edges if u != v}
    )

    # Build adjacency lists
    adj: List[List[int]] = [[] for _ in range(n)]
    for u, v in base_set:
        adj[u].append(v)
        adj[v].append(u)

    dt_adj: List[List[int]] = [[] for _ in range(n)]
    for u, v in dt_set:
        dt_adj[u].append(v)
        dt_adj[v].append(u)

    wedge_rad = math.radians(wedge_deg)
    two_pi = 2.0 * math.pi
    grafted: Set[Edge] = set()

    for u in range(n):
        dt_nbrs = dt_adj[u]
        if not dt_nbrs:
            continue
        ux, uy = points[u]

        # 1. Shortest positive Delaunay edge length d_min(u)
        d_min_sq = float("inf")
        dt_dists: List[Tuple[int, float]] = []
        for w in dt_nbrs:
            dx = points[w][0] - ux
            dy = points[w][1] - uy
            dsq = dx * dx + dy * dy
            dt_dists.append((w, dsq))
            if dsq > 1e-18 and dsq < d_min_sq:
                d_min_sq = dsq

        if not math.isfinite(d_min_sq):
            continue

        # 2. Local Delaunay neighbors within local_mult * d_min(u)
        rad_sq = (local_mult * local_mult) * d_min_sq
        local_angles: List[float] = []
        for w, dsq in dt_dists:
            if dsq <= rad_sq and dsq > 1e-18:
                ang = math.atan2(points[w][1] - uy, points[w][0] - ux)
                if ang < 0.0:
                    ang += two_pi
                local_angles.append(ang)

        if not local_angles:
            continue
        local_angles.sort()

        # 3. Find empty angular wedges >= wedge_deg
        wedges: List[Tuple[float, float]] = []
        k = len(local_angles)
        if k == 1:
            wedges.append((local_angles[0], two_pi))
        else:
            for idx in range(k):
                a1 = local_angles[idx]
                a2 = local_angles[(idx + 1) % k]
                gap = (a2 - a1) % two_pi
                if gap >= wedge_rad:
                    wedges.append((a1, gap))

        if not wedges:
            continue

        # 4. Collect 2-hop graph neighborhood of u (capped for O(n * d^2))
        u_nbrs = adj[u][:degree_cap]
        u_nbr_set = set(adj[u])
        u_nbr_set.add(u)
        two_hop: Set[int] = set()
        for w in u_nbrs:
            for z in adj[w][:degree_cap]:
                if z not in u_nbr_set:
                    two_hop.add(z)

        if not two_hop:
            continue

        # Precompute polar angle & squared distance for 2-hop candidates
        cand_info: List[Tuple[int, float, float]] = []
        for v in two_hop:
            dx = points[v][0] - ux
            dy = points[v][1] - uy
            dsq = dx * dx + dy * dy
            ang = math.atan2(dy, dx)
            if ang < 0.0:
                ang += two_pi
            cand_info.append((v, ang, dsq))

        # 5. For each empty wedge, graft the closest 2-hop vertex strictly inside the wedge
        for start_ang, gap in wedges:
            best_v = -1
            best_dsq = float("inf")
            for v, ang, dsq in cand_info:
                if dsq < best_dsq and _angle_in_wedge(ang, start_ang, gap):
                    best_dsq = dsq
                    best_v = v
            if best_v != -1:
                grafted.add(norm_edge(u, best_v))

    return grafted


if __name__ == "__main__":
    # Quick self-test on a 2-row PCB pin corridor
    pts = [(float(i), 0.0) for i in range(10)] + [(float(i), 1.5) for i in range(10)]
    dt = delaunay_triangulation_2d(pts)
    added = yao_cone_graft(pts, dt, wedge_deg=110.0)
    print(f"Self-test (20-pt PCB corridor): Delaunay={len(dt)} edges, YaoConeGraft added={len(added)} edges")
