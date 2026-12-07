# Requirements Traceability Matrix

| Req ID | Requirement Description | Target Phase | Verification Mechanism | Status |
| :--- | :--- | :--- | :--- | :--- |
| REQ-01 | Isolated Python `.venv` with `numpy`, `matplotlib`, `pytest`, `python-docx`, `python-pptx` and pinned `requirements.txt` | PHASE_01 | `verify_phase.py --phase PHASE_01` (clean imports) | Done |
| REQ-02 | Repository tracking (`WORKFLOW_STATE.md`, `WORKFLOW_LOG.md`, `PHASE_REPORTS/`, `.gitignore`) | PHASE_01 | File existence & non-empty checks | Done |
| REQ-03 | Academic & architectural documentation (`theory_foundation.md`, `architecture.md`, `references.bib`, traceability & acceptance docs) | PHASE_01 | File existence & citation audit | Done |
| REQ-04 | Starter `src/natureroute/` package and `tests/` suite | PHASE_01 | `pytest` smoke test | Done |
| REQ-05 | TSP problem model, distance matrix, and tour validation | PHASE_02 | Unit tests for symmetry, triangle/Euclidean metrics, tour validity | Done |
| REQ-06 | Exact Held-Karp DP baseline and Nearest Neighbor / 2-Opt heuristics | PHASE_03 | Unit tests comparing DP vs brute-force on small $n$ | Done |
| REQ-07 | Configurable Ant Colony Optimization (Ant System) solver with convergence tracking | PHASE_04 | Deterministic seed tests & optimality gap checks | Done |
| REQ-08 | Benchmark & hyperparameter sensitivity experiments | PHASE_05 | Automated experiment runner & CSV/JSON outputs | Done |
| REQ-09 | Publication-quality visualizations (tours, convergence, scaling) | PHASE_06 | Image generation & visual inspection checks | Done |
| REQ-10 | Final academic report (`.docx`), slide deck (`.pptx`), and end-to-end verification | PHASE_07–09 | `verify_phase.py --all` | Done |
