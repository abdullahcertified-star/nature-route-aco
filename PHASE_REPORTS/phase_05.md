# Phase 05 Report: Experimental Plan, Repeated Runs & Sensitivity Analysis

- **Phase**: `PHASE_05`
- **Status**: Completed
- **Timestamp**: `2026-12-08T00:29:00+05:00`

## Summary of Deliverables
1. **Experiment Runner & CLI**:
   - [src/natureroute/experiments.py](file:///D:/CCP%20aLGO/nature-route-aco/src/natureroute/experiments.py): Controlled benchmark suite (`ExperimentConfig`, `run_baselines`, `run_repeated_aco`, `summarize_aco_runs`, `compare_two_opt`, `aggregate_convergence`, `run_sensitivity_analysis`, `run_all_experiments`).
   - [scripts/run_experiments.py](file:///D:/CCP%20aLGO/nature-route-aco/scripts/run_experiments.py): CLI entry point that executes all benchmarks and writes raw CSV/JSON artifacts to `results/`.
2. **Documentation**:
   - [docs/experiment_plan.md](file:///D:/CCP%20aLGO/nature-route-aco/docs/experiment_plan.md): Stopping rule (`num_ants=20`, `num_iterations=30`, 600 evaluations/run), deterministic seed schedule (`4014–4033` for 20-run benchmarks, `4100–4109` for 10-run sensitivity sweeps), and metric definitions.
   - [docs/experimental_results.md](file:///D:/CCP%20aLGO/nature-route-aco/docs/experimental_results.md): Full summary of actual measured results.
3. **Raw Experimental Artifacts (`results/`)**:
   - Per-instance 20-run JSON/CSV: `instance_{a,b,c,d}_runs.{json,csv}`
   - Summaries & comparisons: `baselines_summary.{json,csv}`, `aco_summary.{json,csv}`, `two_opt_comparison.{json,csv}`, `instance_d_comparison.{json,csv}`
   - Convergence curves: `convergence_histories.{json,csv}`
   - Parameter sensitivity (160 runs across `alpha`, `beta`, `rho`, `num_ants`): `sensitivity_runs.csv`, `sensitivity_summary.csv`, `sensitivity_results.json`
4. **Tests & Phase Gate**:
   - [tests/test_experiments.py](file:///D:/CCP%20aLGO/nature-route-aco/tests/test_experiments.py) (4 tests)
   - Updated [scripts/verify_phase.py](file:///D:/CCP%20aLGO/nature-route-aco/scripts/verify_phase.py) with `verify_phase_05`.

## Key Measured Highlights
- **Instance A ($n=9$, Held-Karp optimum `292.613601`)**:
  - ACO: best `292.613601` (`0.0000%` gap), mean `293.191425` (`0.1975%` gap), worst `298.391836`, std `1.778503`.
  - ACO+2-opt: `292.613601` (`0.0000%` gap) across all 20/20 runs (`std=0.0`).
- **Instance B ($n=28$, 20 runs)**:
  - ACO: best `392.501991`, mean `398.634163`, worst `413.645090`, std `6.011128`, mean time `0.2761s`.
  - ACO+2-opt: best/mean/worst `392.137619`, std `0.000000`, mean time `0.9767s` (`1.61%` mean improvement over pure ACO, `20/20` wins).
- **Instance C ($n=75$, 20 runs)**:
  - ACO: best `712.618620`, mean `753.033902`, worst `793.771302`, std `22.794463`, mean time `1.9381s`.
  - ACO+2-opt: best `660.280013`, mean `664.893119`, worst `670.185685`, std `3.118984`, mean time `8.3295s` (`11.63%` mean improvement over pure ACO, `20/20` wins, `11.01%` better than NN Multi-start `747.144257`).
- **Instance D ($n=28$, 3 blocked edges, 20 runs)**:
  - ACO: mean `428.676983` (`+7.54%` vs Instance B ACO, `12.19%` better than NN `start=0`).
  - ACO+2-opt: `422.555699` across all 20/20 runs (`+7.76%` vs Instance B ACO+2-opt, `13.44%` better than NN `start=0`).

## Verification Results
- `.venv\Scripts\python.exe scripts\run_experiments.py`: Completed in `300.45s` (exit code `0`).
- `.venv\Scripts\pytest.exe -v tests`: **43 passed in 1.73s**.
- `.venv\Scripts\python.exe scripts\verify_phase.py --phase PHASE_05`: **`[PASS] PHASE_05`**.
