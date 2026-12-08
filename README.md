# NatureRoute ACO — Ant Colony Optimization for Symmetric & Constrained TSP

**University:** The University of Faisalabad  
**Subject:** Analysis of Algorithms (CS-301) — Complex Computing Problem  
**Group Members:** `2024-bs-cys-11`, `2024-bs-cys-14`, `2024-bs-cys-23`  

**NatureRoute ACO** is a reproducible Analysis of Algorithms (CS-301) project that models campus/urban delivery routing as a Symmetric Traveling Salesman Problem (TSP) with optional blocked-road constraints, solves it using **Ant System (Ant Colony Optimization)** and a **2-opt local search hybrid (ACO + 2-opt)**, and benchmarks performance against exact (**Brute Force**, **Held-Karp DP**) and greedy (**Nearest Neighbour**) baselines.

---

## 1. Problem Formulation

Given a complete (or constrained) undirected weighted graph $G = (V, E)$ with $|V| = n$ nodes (locations) and symmetric Euclidean edge weights:

$$
d(i, j) = \sqrt{(x_i - x_j)^2 + (y_i - y_j)^2}
$$

computed in IEEE-754 `float64`:

- **Objective**: Find a Hamiltonian cycle $\pi = (\pi_0, \pi_1, \dots, \pi_{n-1}, \pi_0)$ visiting every node exactly once and returning to the origin that minimizes total tour length:

$$
L(\pi) = \sum_{k=0}^{n-1} d(\pi_k, \pi_{(k+1) \bmod n})
$$

- **Blocked-Edge Variant (Instance D)**: A subset of edges $B \subset E$ is marked impassable ($d(u, v) = \infty$ for $(u, v) \in B$). Solvers must construct valid tours avoiding $B$ or raise `NoValidTourError` when no feasible continuation exists.

---

## 2. Algorithm Overview

### Solvers Implemented
1. **Brute Force (`src/natureroute/baselines/brute_force.py`)**: Exact enumeration over $(n - 1)! / 2$ canonical tours; $\Theta((n - 1)!)$ time.
2. **Held-Karp Dynamic Programming (`src/natureroute/baselines/held_karp.py`)**: Exact bitmask DP over subsets; $\Theta(n^2 \cdot 2^n)$ time, $\Theta(n \cdot 2^n)$ space.
3. **Nearest Neighbour (`src/natureroute/baselines/nearest_neighbour.py`)**: Greedy construction from node `0` in $\mathcal{O}(n^2)$ time and multi-start across all $n$ origins in $\mathcal{O}(n^3)$ time.
4. **Ant System ACO (`src/natureroute/aco.py`)**:
   - Probabilistic state transition rule:

$$
p_{ij}^k(t) = \frac{[\tau_{ij}(t)]^\alpha \cdot [\eta_{ij}]^\beta}{\sum_{l \in \mathcal{N}_i^k} [\tau_{il}(t)]^\alpha \cdot [\eta_{il}]^\beta}, \quad \eta_{ij} = \frac{1}{d(i, j)}
$$

   - Global pheromone evaporation and deposit:

$$
\tau_{ij}(t+1) = (1 - \rho)\,\tau_{ij}(t) + \sum_{k=1}^{m} \Delta\tau_{ij}^k(t), \quad \Delta\tau_{ij}^k(t) = \frac{Q}{L_k(t)}
$$

   - Includes numerical safeguards: `_ZERO_DIST_ETA = 1e12`, `_MIN_PHEROMONE = 1e-12`, uniform fallback when total transition weight is zero, and `NoValidTourError` on dead-end graphs.
5. **Individual Extension — 2-Opt Local Search (`src/natureroute/local_search.py`)**:
   - First-improvement 2-opt edge-swap refinement (`two_opt`) integrated into ACO (`use_2opt=True`), skipping any swap that would introduce a blocked edge.

---

## 3. Environment Setup (Windows 11 / PowerShell)

All commands below assume **Windows 11** using **PowerShell** from the repository root (`nature-route-aco/`).

```powershell
# 1. Create virtual environment (if not already present)
python -m venv .venv

# 2. Install pinned dependencies
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Core dependencies (`requirements.txt`): `numpy`, `matplotlib`, `pytest`, `python-docx`, `python-pptx`.

---

## 4. Run & Test Commands (Windows 11)

```powershell
# Run the full unit & integration test suite (43 tests)
.\.venv\Scripts\pytest.exe -q

# Run all phase-gate verification checks (PHASE_01 through PHASE_09)
.\.venv\Scripts\python.exe scripts\verify_phase.py --all

# Verify a single phase (e.g., PHASE_09)
.\.venv\Scripts\python.exe scripts\verify_phase.py --phase PHASE_09

# Verify the 5-city arithmetic hand trace against solve_aco
.\.venv\Scripts\python.exe scripts\verify_hand_trace.py

# Re-run full benchmark & sensitivity experiments (writes to results/)
.\.venv\Scripts\python.exe scripts\run_experiments.py

# Regenerate all 8 publication-quality figures (reads data/ and results/, writes figures/)
.\.venv\Scripts\python.exe scripts\generate_plots.py

# Rebuild academic report (DOCX) and presentation (PPTX) in deliverables/
.\.venv\Scripts\python.exe scripts\build_report.py
.\.venv\Scripts\python.exe scripts\build_presentation.py
```

---

## 5. Dataset & Experiment Summary

All benchmark instances are generated deterministically using `numpy.random.default_rng(4014)` (`PCG64`, seed `4014`) on $[0.0, 100.0) \times [0.0, 100.0)$ in `float64`.

| Instance | Cities $n$ | Blocked Edges | Purpose |
| :--- | :---: | :---: | :--- |
| `instance_a` | 9 | 0 | Exact ground-truth verification (Brute Force & Held-Karp) |
| `instance_b` | 28 | 0 | Medium-scale baseline vs. ACO comparison & sensitivity |
| `instance_c` | 75 | 0 | Large-scale scalability & convergence benchmark |
| `instance_d` | 28 | 3 | Constrained routing: Instance B with edges `(1, 24)`, `(10, 22)`, `(17, 24)` blocked |

### Key Verified Experimental Results (`results/`)
Default ACO configuration: `num_ants = 20`, `num_iterations = 30`, `alpha = 1.0`, `beta = 2.0`, `rho = 0.5`, `Q = 100.0`, 20 independent runs per mode.

- **Exact Optimality (Instance A, $n = 9$)**:
  - Brute Force & Held-Karp exact optimum: **`292.6136`** (`0.0304 s` vs. `0.0031 s`).
  - Nearest Neighbour (start `0`): `337.8231`; Multi-start NN: `308.5770`.
  - ACO (`use_2opt=False`): best `292.6136` (`0.0000%` gap), mean `293.1914` (`0.1975%` gap).
  - ACO + 2-opt (`use_2opt=True`): **`292.6136` across all 20/20 runs** (`0.0000%` mean gap, `0.0` std).
- **Medium & Large Scale (Instances B & C)**:
  - **Instance B ($n = 28$ cities)**: Multi-start NN `443.7963` vs. ACO mean `398.6342` vs. ACO + 2-opt **`392.1376`** (`0.0` std).
  - **Instance C ($n = 75$ cities)**: Multi-start NN `747.1443` vs. ACO mean `753.0339` (best `712.6186`) vs. ACO + 2-opt mean **`664.8931`** (best **`660.2800`**, `11.63%` mean improvement over pure ACO).
  - Across all 80 paired runs (Instances A–D), **ACO + 2-opt achieved 62 wins, 18 ties, and 0 losses** against pure ACO.
- **Constrained Routing (Instance D, $n = 28$, 3 blocked edges)**:
  - ACO + 2-opt achieved **`422.5557`** across all 20/20 runs (`13.44%` improvement over single-start NN `488.1907`), incurring a `7.76%` detour penalty relative to unconstrained Instance B.
- **Sensitivity Analysis (Instance B, 160 runs across $\alpha, \beta, \rho, m$)**:
  - Balanced/stronger heuristic weight $\beta \in \{3.0, 5.0\}$ and $\alpha = 1.0$ yielded the lowest mean lengths (`394.0034` and `394.7176`) and smallest variance ($\text{std} = 3.28$ at $\beta = 3.0$).

---

## 6. Repository Structure

```text
nature-route-aco/
├── data/                           # Deterministic benchmark instances (instance_{a,b,c,d}.json)
├── deliverables/                   # Generated DOCX report & PPTX slide deck
├── docs/                           # Theory, architecture, complexity, Q&A, hand trace, QA checklists
├── figures/                        # 8 publication-quality plots (300-DPI PNG + vector PDF)
├── PHASE_REPORTS/                  # Per-phase execution reports & final QA audit
├── results/                        # Raw CSV & JSON outputs from benchmark & sensitivity runs
├── scripts/
│   ├── build_presentation.py       # Programmatic PPTX generator (10 slides + speaker notes)
│   ├── build_report.py             # Programmatic DOCX generator (tables + embedded figures)
│   ├── generate_plots.py           # Plot generator (reads data/ and results/ only)
│   ├── run_experiments.py          # Benchmark & sensitivity runner
│   ├── verify_hand_trace.py        # Independent 5-city hand-trace verifier
│   └── verify_phase.py             # Phase-gate verification CLI (--phase / --all)
├── src/natureroute/
│   ├── baselines/
│   │   ├── brute_force.py          # Exact Brute Force TSP solver
│   │   ├── held_karp.py            # Exact Held-Karp bitmask DP solver
│   │   └── nearest_neighbour.py    # Greedy Nearest Neighbour (single & multi-start)
│   ├── aco.py                      # Ant System ACO solver
│   ├── dataset.py                  # Seed-4014 instance generator & JSON loader
│   ├── experiments.py              # Experiment orchestration & statistics
│   ├── graph.py                    # Graph model & blocked-edge validation
│   ├── local_search.py             # 2-opt local search refinement
│   └── tour.py                     # Tour validation & length calculation
├── tests/                          # Pytest suite (43 tests across 6 test modules)
├── .gitignore
├── LICENSE
├── pyproject.toml
├── README.md
├── requirements.txt
├── WORKFLOW_LOG.md
└── WORKFLOW_STATE.md
```

---

## 7. Academic Integrity & Reproducibility Note

- All experimental metrics, tables, and plots in `results/`, `figures/`, `docs/`, and `deliverables/` are generated programmatically from deterministic code (`seed = 4014`) without fabricated values or manual edits.
- Literature references are documented in [`docs/references.bib`](docs/references.bib) (Dorigo et al. 1996, Dorigo & Stützle 2004, Held & Karp 1962, Karp 1972, Croes 1958).
- See [`LICENSE`](LICENSE) for repository licensing terms.
