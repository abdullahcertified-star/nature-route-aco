# Report & Presentation QA Checklist (`PHASE_08`)

## 1. Deliverable Inventory & Structural Verification
| Deliverable | Path | Status | Verification Details |
| :--- | :--- | :---: | :--- |
| Report Builder Script | `scripts/build_report.py` | PASS | Reads directly from `results/*.csv` and `figures/*.png`; zero fabricated values |
| Academic Report (DOCX) | `deliverables/NatureRoute_Academic_Report.docx` | PASS | `5,291,195` bytes; `14` tables/blocks, `8` embedded 300-DPI figures, `91` paragraphs |
| Presentation Builder Script | `scripts/build_presentation.py` | PASS | Reads directly from `results/*.csv` and `figures/*.png`; 16:9 widescreen layout |
| Slide Deck (PPTX) | `deliverables/NatureRoute_Presentation.pptx` | PASS | `4,016,882` bytes; `10` slides, `10/10` slides with speaker notes, `7` embedded plots |

---

## 2. Content Completeness Checklist

### Academic Report (`NatureRoute_Academic_Report.docx`)
- [x] **Title Page & Abstract**: Project metadata (seed `4014`, `43/43` tests) and concise summary of verified findings.
- [x] **Chapter 1 — Introduction & Problem Formulation**: Symmetric TSP definition, NP-hardness (Karp 1972), blocked-edge campus routing formulation.
- [x] **Chapter 2 — Theoretical Foundation**: Ant System state transition rule, evaporation & deposit equations, Held-Karp DP, Nearest Neighbour, 2-Opt.
- [x] **Chapter 3 — Dataset Specification & Architecture**: Instances A–D (`n = 9, 28, 75, 28`), `PCG64` seed `4014`, `float64` policy, Instance D blocked edges `(1, 24), (10, 22), (17, 24)`, module table, **Figure 1** (`01_campus_graph.png`).
- [x] **Chapter 4 — Methodology & Pseudocode**: Numerical safeguards (`_ZERO_DIST_ETA`, `_MIN_PHEROMONE`, uniform fallback, `NoValidTourError`), Algorithm 1 (`solve_aco`), Algorithm 2 (`two_opt`).
- [x] **Chapter 5 — 5-City Arithmetic Hand Trace**: Coordinates A–E, distance matrix, Ant 1–3 tours (`20.0`, `18.0`, `23.211103`), updated $\tau(1)$ matrix, verified against `scripts/verify_hand_trace.py`.
- [x] **Chapter 6 — Algorithmic Complexity Analysis**: Best/Average/Worst-case time and space complexity table for all 6 solvers + empirical runtime scaling (`7.02x` vs `(75/28)^2 = 7.17x`).
- [x] **Chapter 7 — Experimental Results & Visual Analysis**:
  - [x] `baselines_summary.csv` table
  - [x] `aco_summary.csv` table & Instance A optimality gap (`0.1975%` ACO, `0.0000%` ACO+2-opt)
  - [x] **Figures 2–6** (`02_best_routes.png`, `03_aco_convergence.png`, `04_runtime_comparison.png`, `05_tour_length_comparison.png`, `06_repeated_run_boxplots.png`)
  - [x] `two_opt_comparison.csv` table (`62` wins / `18` ties / `0` losses)
  - [x] `sensitivity_summary.csv` table + **Figure 7** (`07_parameter_sensitivity.png`)
  - [x] `instance_d_comparison.csv` table + **Figure 8** (`08_instance_d_blocked_roads.png`)
- [x] **Chapter 8 — Analytical Discussion**: All 12 core DAA & experimental Q&As grounded in `results/`.
- [x] **Chapter 9 & References**: Conclusion, future work, and all 5 BibTeX references from `docs/references.bib`.

### Presentation (`NatureRoute_Presentation.pptx`)
- [x] **Slide Count**: 10 slides (within 8–10 slide requirement).
- [x] **Speaker Notes**: Present on all 10/10 slides.
- [x] **Embedded Plots**: 7 high-resolution 300-DPI PNG figures embedded cleanly without clipping (`01_campus_graph`, `03_aco_convergence`, `04_runtime_comparison`, `05_tour_length_comparison`, `06_repeated_run_boxplots`, `07_parameter_sensitivity`, `08_instance_d_blocked_roads`).

---

## 3. PDF Export Check (System Environment)
- **MS Word COM (`Word.Application`)**: **UNAVAILABLE** — PowerShell `New-Object -ComObject Word.Application` failed with `80040154 Class not registered (REGDB_E_CLASSNOTREG)`.
- **MS PowerPoint COM (`PowerPoint.Application`)**: **UNAVAILABLE** — PowerShell `New-Object -ComObject PowerPoint.Application` failed with `80040154 Class not registered (REGDB_E_CLASSNOTREG)`.
- **LibreOffice (`soffice`)**: **UNAVAILABLE** — Not installed in `PATH` or `C:\Program Files\LibreOffice\program\soffice.exe`.
- **Outcome**: PDF exports of `.docx` and `.pptx` were skipped because neither Microsoft Office COM automation nor LibreOffice is installed on this host. Both editable `.docx` and `.pptx` deliverables are generated and verified, and all 8 standalone figures already have vector `.pdf` exports in `figures/`.
