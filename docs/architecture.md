# System Architecture: NatureRoute ACO

## 1. Overview
`natureroute` is a modular, reproducible Python package for solving the Traveling Salesperson Problem (TSP) using Ant Colony Optimization (ACO) and benchmarking it against exact (Held-Karp) and classical heuristic (Nearest Neighbor, 2-Opt) baselines.

## 2. Repository Layout

```text
nature-route-aco/
├── .venv/                         # Isolated Python virtual environment (gitignored)
├── docs/                          # Academic, architectural, and verification docs
│   ├── acceptance_criteria.md
│   ├── architecture.md
│   ├── references.bib
│   ├── requirements_traceability.md
│   └── theory_foundation.md
├── PHASE_REPORTS/                 # Structured per-phase execution reports
├── scripts/
│   └── verify_phase.py            # Automated phase gate verification CLI
├── src/
│   └── natureroute/               # Core installable/importable package
│       ├── __init__.py
│       └── baselines/
│           └── __init__.py
├── tests/                         # Pytest unit and integration test suite
├── .gitignore
├── requirements.txt
├── WORKFLOW_LOG.md                # Append-only timestamped execution log
└── WORKFLOW_STATE.md              # Current phase status and progress tracker
```

## 3. Planned Module Architecture (Phases 02–09)

| Module | Responsibility |
| :--- | :--- |
| `natureroute.tsp` | Problem representation (`TSPInstance`), Euclidean/symmetric distance matrix construction, tour validation, and tour length computation. |
| `natureroute.baselines.held_karp` | Exact Held-Karp dynamic programming solver for small $n$ ground-truth optimality. |
| `natureroute.baselines.nearest_neighbor` | Deterministic Nearest Neighbor greedy baseline. |
| `natureroute.baselines.two_opt` | 2-Opt local search improvement heuristic. |
| `natureroute.aco` | Ant System / ACO solver with configurable $\alpha, \beta, \rho, Q$, colony size $m$, iterations $T$, seeded RNG, and per-iteration convergence history. |
| `natureroute.experiments` | Reproducible benchmark runner, parameter sensitivity sweeps, statistical aggregation, and CSV/JSON artifact export. |
| `natureroute.visualization` | Matplotlib plotting utilities for tour maps, convergence curves, and runtime/quality comparisons. |
| `natureroute.reporting` | Automated generation of academic deliverables (`.docx` report, `.pptx` presentation). |

## 4. Design Principles
- **Determinism & Reproducibility**: All stochastic components accept explicit `numpy.random.Generator` seeds.
- **Separation of Concerns**: Problem representation, solvers, experiment runners, and plotting are decoupled.
- **Verification-Driven Progression**: Each phase is gated by `scripts/verify_phase.py --phase PHASE_XX` before advancing.
