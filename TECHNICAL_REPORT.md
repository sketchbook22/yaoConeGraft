# `YaoConeGraft`: Zero-$k$-d-Tree 2-Hop Local Empty-Wedge Graph Repair for 2D Euclidean TSP

**Technical Summary & Experimental Report**  
*Standalone primitive report — for the companion `lensGraft` primitive, see [lensGraft (DOI: 10.5281/zenodo.24992310)](https://doi.org/10.5281/zenodo.24992310).*

---

## Abstract

We present **`2-Hop Local YaoConeGraft`**, an adaptive, zero-$k$-d-tree geometric candidate-set grafting operator for 2D Euclidean graphs. Unlike classic fixed-cone Yao graphs (Yao, 1982), `YaoConeGraft` detects empty angular wedges of width $\ge \phi$ ($\phi = 110^\circ$) among each vertex's local Delaunay neighbors (within $3\,d_{\min}(u)$) and scans **only the vertex's 2-hop graph neighborhood** to graft the closest non-adjacent vertex inside that wedge—running in **$O(n \cdot d^2)$** time with degree cap $d$ and zero spatial index.

Across **`80,000`-edge 2D sweeps** (Uniform, Clustered, PCB, and Grid regimes) and native C (`-O3`) benchmarks at `n = 10,000`, `2-Hop Local YaoConeGraft` matches a global $k$-d tree cone query **bit-for-bit** across all `80,000` edges while running in **`64.3 ms`** on `n = 10,000` PCB (`3.4×` faster than global $k$-d cone queries and **`15.8×` faster** than fixed `k-d Yao-8`). It breaks the PCB pin-row corridor recall wall (`-33.3%` PCB misses, `4.3×` fewer total misses than `Quadrant 3-NN`, and `9.8×` fewer than `Fixed Yao-8`), rescues `pr2392` (`2 → 0` misses), and achieves `0` misses across 19 standard TSPLIB instances (`3,302` non-coincident edges).

---

## 1. Formal Definition & Algorithm

### Zero-$k$-d-Tree `2-Hop Local YaoConeGraft`
Given a 2D Euclidean point set $P \subset \mathbb{R}^2$ and a base geometric graph $G = (V, E)$ containing the 2D Delaunay triangulation $DT$:

1. For each vertex $u \in V$, let $d_{\min}(u)$ be the length of its shortest positive Delaunay edge, and consider its *local* Delaunay neighbors $N_{\text{loc}}(u) = \{w \in N_{DT}(u) : \|u - w\| \le 3\,d_{\min}(u)\}$.
2. Sort the polar angles of $N_{\text{loc}}(u)$ around $u$.
3. For every empty angular wedge between consecutive sorted neighbors of width $\ge \phi$ (default $\phi = 110^\circ$, or $\phi = 95^\circ$ for max-recall PCB mode):
   - Scan **only $u$'s 2-hop graph neighborhood** $N_G^{(2)}(u) \setminus (N_G(u) \cup \{u\})$.
   - Graft the closest vertex $v \in N_G^{(2)}(u)$ whose polar angle lies strictly inside the empty wedge.

**Complexity:** **$O(n \cdot d^2)$** with vertex degree cap $d$ (zero $k$-d tree or spatial index).

---

## 2. Main Verified Results

### 2.1 `80,000`-Edge 2D Sweeps & Pareto Comparison
* **Sweep A (`bench_yaocone_80k.c`, 1,000 maps × `n = 80`, 2-opt+Or-opt ILS):**
  - `2-Hop Local Yao(110°, short3x)` matched a global $k$-d tree cone query **bit-for-bit** across all `80,000` edges (`14.50` deg, **`55` misses** vs. `2-Pass(215°)` `82` misses; PCB misses `66 → 49`), beating looser `2-Pass(245° → 240°)` at matched degree (`14.48` deg, `63` misses, `62` PCB).
  - At large $n$, it serves as a fast $O(n \cdot d^2)$ 2-hop local approximation.
* **Sweep B (`bench_yaocone_full.c`, 1,000 maps × `n = 80`, vs. Fixed Yao-6/8 & Quadrant NN):**
  - Baselines: `Fixed Yao-6` (`1,252` misses), `Q2NN` (`805`), `Fixed Yao-8` (`567`), `Del+Q2NN` (`518`), `Q3NN` (`249`).
  - On the `20,000` PCB edges, pure `2-Pass` plateaus at `46–47` misses (`2P(215°)`: `57`), whereas `2P(215°) + 2-Hop Yao(95°)` drops PCB misses to **`38`** (**`-33.3%`**).
  - `2P(225°) + 2-Hop Yao(110°)` achieves the lowest total misses (**`58` / `80,000` = `99.928%`**, **`4.3×` fewer** than `Q3NN`, **`9.8×` fewer** than `Fixed Yao-8`).
* **TSPLIB Highlights:** Rescues `pr2392` (`2 → 0` misses), cuts hard PCB misses across 10 PCB maps (`9 → 5`), and hits **`100.000%` (`0` misses)** across 19 standard TSPLIB instances (`3,302` non-coincident edges).

### 2.2 Native C (`-O3`) Build Speed (`n = 10,000`, PCB)
* `2P + 2-Hop Local YaoCone(110°)`: **`64.3 ms`** (`+26 ms` over `2-Pass`, `19.84` deg)
* **`3.4×` faster** than `2P + Global k-d Yao` (`217.0 ms`, `19.84` deg)
* **`15.8×` faster** than `k-d Fixed Yao-8` (`1,014.4 ms`, `12.69` deg)

### 2.3 End-to-End `n = 1,000` Proxy Tours (60-kick Candidate-2-Opt ILS, 5-map avg)
* On `PCB_1000`, `2P + 2-Hop Yao` achieves the **#1 shortest tour** (`18,059.6`, **`-2.88%`** vs. Delaunay, **`-1.30%`** vs. `2-Pass` alone, **`-0.71%`** vs. `Q2NN`).
* On `Clustered_1000`, pure `2-Pass` remains leaner and #1 (`-3.33%`), confirming `YaoConeGraft` is specifically a **corridor / PCB / max-recall** primitive.

### 2.4 Honest Negative Result (LKH-2.0.9 Multi-Seed `SUBGRADIENT = YES`)
* Under LKH-2.0.9's default `SUBGRADIENT = YES` (`MAX_CANDIDATES = 5`, 5 seeds, `n = 1k–10k`), stock `LKH DELAUNAY` already matches `POPMUSIC` within `0.00%–0.03%`, and adding `2-Hop Yao` yields no tour-length improvement inside LKH's `MAX_CAND = 5` pipeline. Its value is as a **high-recall, zero-$k$-d-tree candidate-set primitive** for exact solvers (Concorde), corridor-heavy routing, and sparse geometric graphs.

---

## 3. Artifacts & Figures
* `figures/16_yaocone_80k_pareto.{png,svg}` — 80,000-edge 2D `YaoConeGraft` vs. Fixed Yao-6/8 & Quadrant NN Pareto frontier
* `figures/17_yaocone_infographic.{png,svg}` — `2-Hop Local YaoConeGraft` 4-panel overview & `n = 10,000` native C timing

---

## 4. AI Disclosure
AI coding and research assistants (LLMs) were used extensively in the research exploration, Python/C99 implementation, benchmarking harness design, chart generation, and documentation drafting for `YaoConeGraft`. The human author directed the project and executed the tests and benchmarks, but has not exhaustively audited every line of generated code or every claim. Users should independently verify results before relying on them; the project is provided "AS IS" without warranty under the MIT License.
