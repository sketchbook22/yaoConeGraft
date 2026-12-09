# `YaoConeGraft` — Verified Wins & Reportable Findings

A focused summary of empirically verified findings for **`2-Hop Local YaoConeGraft`** (zero-$k$-d-tree empty-wedge graph repair for 2D Euclidean TSP and corridor-heavy point sets).

---

## Headline Result: Zero-$k$-d-Tree `2-Hop Local YaoConeGraft` (`≥ 110°` Empty Delaunay Wedge)

* **What it is:** An adaptive, graph-local alternative to fixed-cone Yao graphs. For each vertex $u$, sort its local Delaunay neighbors within $3\,d_{\min}(u)$; for any empty angular wedge of width $\ge 110^\circ$ (or $\ge 95^\circ$), scan **only $u$'s 2-hop graph neighborhood** and graft the closest vertex inside that wedge. Complexity: **$O(n \cdot d^2)$**, zero spatial index.
* **Bit-for-Bit Accuracy (`80,000` edges, Sweep A):** Searching only the 2-hop graph neighborhood matches a global $k$-d tree cone query **100% bit-for-bit** across all `80,000` edges (`14.50` deg, `55` misses vs. `82` for `2-Pass` alone).
* **Breaks the PCB Corridor Recall Wall (`80,000` edges, Sweep B):**
  * Drops PCB misses from `57 → 38` (**`-33.3%`**) at $\phi = 95^\circ$.
  * Hits **`58` / `80,000` total misses (`99.928%` recall)** — **`4.3×` fewer** than `Quadrant 3-NN` (`249`) and **`9.8×` fewer** than `Fixed Yao-8` (`567`).
  * Rescues `pr2392` (`2 → 0` misses), cuts hard PCB misses across 10 PCB maps (`9 → 5`), and hits **`100.000%` (`0` misses)** across 19 standard TSPLIB maps (`3,302` non-coincident edges).
* **Native C (`-O3`) Speed (`n = 10,000` PCB):** **`64.3 ms`** (`+26 ms` over `2-Pass`) — **`3.4×` faster** than `Global k-d YaoCone` (`217.0 ms`) and **`15.8×` faster** than `k-d Fixed Yao-8` (`1,014.4 ms`).
* **Proxy Tour Quality (`PCB_1000`, 60-kick Candidate-2-Opt ILS):** Wins **#1 shortest tour** (`18,059.6`, **`-2.88%`** vs. Delaunay, **`-1.30%`** vs. `2-Pass` alone, **`-0.71%`** vs. `Q2NN`).
* **Visuals:** `figures/16_yaocone_80k_pareto.{png,svg}`, `figures/17_yaocone_infographic.{png,svg}`.

## Honest Caveat
* Inside LKH-2.0.9 under default `SUBGRADIENT = YES` (`MAX_CANDIDATES = 5`), stock `LKH DELAUNAY` already matches `POPMUSIC` within `0.00%–0.03%`, so `YaoConeGraft` does not improve LKH's 2D `MAX_CAND = 5` tour lengths. Its strength is as a fast, spatial-index-free **max-recall / PCB-corridor candidate-set primitive**.
