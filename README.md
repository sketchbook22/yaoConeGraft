# `YaoConeGraft`

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.24992857.svg)](https://doi.org/10.5281/zenodo.24992857)

**Zero-$k$-d-Tree 2-Hop Local Empty-Wedge Graph Repair for 2D Euclidean TSP**

`2-Hop Local YaoConeGraft` is an adaptive, spatial-index-free geometric grafting operator for 2D Euclidean graphs. Unlike classic fixed-cone Yao graphs (Yao, 1982), it detects empty angular wedges ($\ge 110^\circ$) among each vertex's local Delaunay neighbors (within $3\,d_{\min}(u)$) and scans **only the vertex's 2-hop graph neighborhood** to graft the closest non-adjacent vertex inside that wedge—running in **$O(n \cdot d^2)$** time with degree cap $d$ and zero $k$-d tree.

---

## Key Verified Results (2D)

* **Bit-for-Bit Match with Global $k$-d Tree (`80,000` edges, Sweep A):** Scanning only the 2-hop graph neighborhood matches a global $k$-d tree cone query **100% bit-for-bit** across all `80,000` edges (`14.50` deg, `55` misses).
* **Breaks the PCB Corridor Recall Wall (`80,000` edges, Sweep B):**
  * Drops hard PCB misses by **`-33.3%`** (`57 → 38` at $\phi = 95^\circ$).
  * Reaches **`58` / `80,000` total misses (`99.928%` recall)** — **`4.3×` fewer** than `Quadrant 3-NN` (`249`) and **`9.8×` fewer** than `Fixed Yao-8` (`567`).
  * Rescues `pr2392` (`2 → 0` misses) and hits **`100.000%` (`0` misses)** across 19 standard TSPLIB instances (`3,302` non-coincident edges).
* **Native C (`-O3`) Speed (`n = 10,000`, PCB):** Runs in **`64.3 ms`** (`+26 ms` over `2-Pass`) — **`3.4×` faster** than `Global k-d YaoCone` (`217.0 ms`) and **`15.8×` faster** than `k-d Fixed Yao-8` (`1,014.4 ms`).
* **Proxy Tour Quality (`PCB_1000`, 60-kick Candidate-2-Opt ILS):** Wins **#1 shortest tour** (`18,059.6`, **`-2.88%`** vs. Delaunay, **`-1.30%`** vs. `2-Pass` alone).

### Honest Limitation
* Under LKH-2.0.9's default `SUBGRADIENT = YES` (`MAX_CANDIDATES = 5`), stock `LKH DELAUNAY` already matches `POPMUSIC` within `0.00%–0.03%`, so `YaoConeGraft` does not improve LKH's 2D `MAX_CAND = 5` tour lengths. Its strength is as a fast, spatial-index-free **max-recall / PCB-corridor candidate-set primitive**.

See [TECHNICAL_REPORT.md](TECHNICAL_REPORT.md) and [FINDINGS_WINS.md](FINDINGS_WINS.md) for full details.

---

## Repository Contents

* `yaoconegraft.py` — Standalone, zero-dependency Python reference implementation (includes 2D Bowyer–Watson Delaunay + `yao_cone_graft`)
* `benchmark_yaocone.py` — Reproducible TSPLIB benchmark (`python3 benchmark_yaocone.py`: rescues `25 → 14` Delaunay misses across 19 TSPLIB maps standalone)
* `data/` — Official TSPLIB95 benchmark instances (`.tsp`, `.opt.tour`)
* `TECHNICAL_REPORT.md` & `FINDINGS_WINS.md` — Formal definition, complexity, and verified benchmark results
* `figures/` — `16_yaocone_80k_pareto.{png,svg}` and `17_yaocone_infographic.{png,svg}`
* `LICENSE` (MIT), `CITATION.cff`, and `ATTRIBUTIONS.md`

---

## AI Disclosure

AI coding and research assistants (LLMs) were used extensively in the research exploration, Python/C99 implementation, benchmarking harness design, chart generation, and documentation drafting for `YaoConeGraft`. The human author directed the project and executed the tests and benchmarks, but has not exhaustively audited every line of generated code or every claim. Users should independently verify results before relying on them; the project is provided "AS IS" without warranty under the MIT License.

---

## Citation & License

Licensed under the [MIT License](LICENSE). Permanently archived on Zenodo: **[DOI: 10.5281/zenodo.24992857](https://doi.org/10.5281/zenodo.24992857)**. See [CITATION.cff](CITATION.cff) for citation metadata and [ATTRIBUTIONS.md](ATTRIBUTIONS.md) for references.
