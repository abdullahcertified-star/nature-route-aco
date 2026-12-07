# Phase 06 Report: Plots & Visualizations

- **Phase**: `PHASE_06`
- **Status**: Completed
- **Timestamp**: `2026-12-08T00:34:00+05:00`

## Summary of Deliverables
1. **Plotting Script**:
   - [scripts/generate_plots.py](file:///D:/CCP%20aLGO/nature-route-aco/scripts/generate_plots.py): Standalone Matplotlib script reading exclusively from `data/` and `results/` (no solver imports or synthetic data) to produce all 8 publication-quality figures.
2. **Generated Figures (`figures/`, 16 files total: 8 × 300-DPI PNG + 8 × vector PDF)**:
   - `01_campus_graph.{png,pdf}` — Campus graph topology (`instance_a`, `instance_b`, `instance_c`).
   - `02_best_routes.{png,pdf}` — Best Hamiltonian tours across Instances A–C (NN Multi-start vs. Pure ACO vs. ACO+2-opt).
   - `03_aco_convergence.{png,pdf}` — ACO vs. ACO+2-opt mean best-so-far convergence curves with `±1 SD` shaded bands across Instances A–D.
   - `04_runtime_comparison.{png,pdf}` — Log-scale grouped bar chart of solver runtimes across Instances A–D.
   - `05_tour_length_comparison.{png,pdf}` — Grouped bar chart with `±1 SD` error bars comparing baselines, ACO, and ACO+2-opt.
   - `06_repeated_run_boxplots.{png,pdf}` — Box-and-whisker distributions with overlaid scatter points across 20 runs (seeds `4014–4033`).
   - `07_parameter_sensitivity.{png,pdf}` — One-factor-at-a-time (OFAT) sensitivity line plots for `alpha`, `beta`, `rho`, and `num_ants` on Instance B.
   - `08_instance_d_blocked_roads.{png,pdf}` — Blocked-road adaptation comparing Instance B (`392.14`) vs. Instance D (`422.56`, `+7.76%` detour avoiding `(1,24)`, `(10,22)`, `(17,24)`).
3. **Documentation & Phase Gate**:
   - [docs/visualization_notes.md](file:///D:/CCP%20aLGO/nature-route-aco/docs/visualization_notes.md): Complete figure index, data-source mapping, and styling standards.
   - Updated [scripts/verify_phase.py](file:///D:/CCP%20aLGO/nature-route-aco/scripts/verify_phase.py) with `verify_phase_06`.

## Verification Results
- `.venv\Scripts\python.exe scripts\generate_plots.py`: Exited `0`, generated 16 files in `figures/`.
- `.venv\Scripts\python.exe scripts\verify_phase.py --phase PHASE_06`: **`[PASS] PHASE_06`**.
- `$env:PYTHONPATH='src'; .venv\Scripts\pytest.exe -v tests`: **43 passed in 1.83s**.
