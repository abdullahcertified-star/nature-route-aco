# Experimental Results (`PHASE_05`)

All results below are measured directly from the executed `scripts/run_experiments.py` suite under the controlled protocol defined in [experiment_plan.md](experiment_plan.md) (`num_ants = 20`, `num_iterations = 30`, seeds `4014–4033` for 20-run benchmarks, seeds `4100–4109` for 10-run sensitivity sweeps). Raw per-run CSV/JSON artifacts and convergence histories are stored in `results/`.

---

## 1. Baseline Solver Results (`results/baselines_summary.csv`)

| Instance | $n$ | Blocked | Algorithm | Tour Length | Runtime (s) |
| :--- | :---: | :---: | :--- | :---: | :---: |
| `instance_a` | 9 | 0 | Brute Force | `292.613601` | `0.030376` |
| `instance_a` | 9 | 0 | Held-Karp | `292.613601` | `0.003146` |
| `instance_a` | 9 | 0 | Nearest Neighbour (`start=0`) | `337.823150` | `0.000037` |
| `instance_a` | 9 | 0 | Nearest Neighbour Multi-start | `308.577020` | `0.000259` |
| `instance_b` | 28 | 0 | Nearest Neighbour (`start=0`) | `477.295405` | `0.000182` |
| `instance_b` | 28 | 0 | Nearest Neighbour Multi-start | `443.796299` | `0.005415` |
| `instance_c` | 75 | 0 | Nearest Neighbour (`start=0`) | `761.673886` | `0.001206` |
| `instance_c` | 75 | 0 | Nearest Neighbour Multi-start | `747.144257` | `0.095939` |
| `instance_d` | 28 | 3 | Nearest Neighbour (`start=0`) | `488.190689` | `0.000180` |
| `instance_d` | 28 | 3 | Nearest Neighbour Multi-start | `458.516674` | `0.005528` |

---

## 2. Repeated ACO & ACO+2-opt Benchmarks (`R = 20` runs, `results/aco_summary.csv`)

| Instance | Solver | Runs | Best | Mean | Worst | Std Dev | Mean Runtime (s) |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| `instance_a` | ACO | 20 | `292.613601` | `293.191425` | `298.391836` | `1.778503` | `0.040369` |
| `instance_a` | ACO+2-opt | 20 | `292.613601` | `292.613601` | `292.613601` | `0.000000` | `0.067458` |
| `instance_b` | ACO | 20 | `392.501991` | `398.634163` | `413.645090` | `6.011128` | `0.276149` |
| `instance_b` | ACO+2-opt | 20 | `392.137619` | `392.137619` | `392.137619` | `0.000000` | `0.976711` |
| `instance_c` | ACO | 20 | `712.618620` | `753.033902` | `793.771302` | `22.794463` | `1.938135` |
| `instance_c` | ACO+2-opt | 20 | `660.280013` | `664.893119` | `670.185685` | `3.118984` | `8.329520` |
| `instance_d` | ACO | 20 | `422.920070` | `428.676983` | `438.803145` | `4.527177` | `0.362870` |
| `instance_d` | ACO+2-opt | 20 | `422.555699` | `422.555699` | `422.555699` | `0.000000` | `0.833594` |

### Instance A Optimality Gap (vs Held-Karp Optimum `292.613601`)
- **ACO (`use_2opt=False`)**: Best gap `0.0000%`, Mean gap `0.1975%`, Worst gap `1.9747%`.
- **ACO+2-opt (`use_2opt=True`)**: Best gap `0.0000%`, Mean gap `0.0000%`, Worst gap `0.0000%` (20/20 runs reached the exact optimum).
- By comparison, Nearest Neighbour (`start=0`) had a `15.4503%` gap and NN Multi-start had a `5.4555%` gap.

---

## 3. Paired 2-opt Extension Comparison (`results/two_opt_comparison.csv`)

Across all four instances on the same 20 seeds (`4014–4033`):

| Instance | ACO Mean | ACO+2-opt Mean | Mean Improvement (%) | Max Improvement (%) | 2-opt Wins / Ties | Runtime Overhead |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| `instance_a` | `293.191425` | `292.613601` | `0.1936%` | `1.9365%` | `2 / 18` | `1.67x` |
| `instance_b` | `398.634163` | `392.137619` | `1.6087%` | `5.1995%` | `20 / 0` | `3.54x` |
| `instance_c` | `753.033902` | `664.893119` | `11.6294%` | `15.7359%` | `20 / 0` | `4.30x` |
| `instance_d` | `428.676983` | `422.555699` | `1.4175%` | `3.7027%` | `20 / 0` | `2.30x` |

**Key Observation**: On the 75-city `instance_c`, pure ACO with 30 iterations suffers from high variance (`std = 22.79`, mean `753.03` vs NN Multi-start `747.14`), whereas integrating 2-opt reduces mean tour length by `11.63%` (`664.89`) and cuts standard deviation by `86.3%` (`3.12`), outperforming NN Multi-start by `11.01%`.

---

## 4. Parameter Sensitivity Analysis (`instance_b`, `use_2opt=False`, `results/sensitivity_summary.csv`)

10 independent runs (`seeds 4100–4109`) per parameter value, varying one factor at a time from `alpha=1.0, beta=2.0, rho=0.5, num_ants=20`:

| Parameter | Value | Best | Mean | Worst | Std Dev | Mean Runtime (s) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| `alpha` | `0.5` | `421.691194` | `440.535464` | `458.672784` | `11.518431` | `0.294048` |
| `alpha` | `1.0` | `393.493686` | `399.809479` | `410.689798` | `6.381184` | `0.260652` |
| `alpha` | `2.0` | `392.137619` | `407.474154` | `439.880545` | `16.003586` | `0.267916` |
| `alpha` | `3.0` | `392.137619` | `417.319747` | `438.505839` | `19.024679` | `0.270886` |
| `beta` | `1.0` | `410.833198` | `429.349761` | `448.248243` | `13.988569` | `0.257138` |
| `beta` | `2.0` | `393.493686` | `399.809479` | `410.689798` | `6.381184` | `0.263718` |
| `beta` | `3.0` | `392.501991` | `394.003424` | `403.245864` | `3.277499` | `0.290648` |
| `beta` | `5.0` | `392.501991` | `394.717570` | `403.245864` | `4.499630` | `0.260501` |
| `rho` | `0.1` | `392.137619` | `400.874913` | `412.912618` | `7.342310` | `0.288249` |
| `rho` | `0.3` | `393.493686` | `398.080362` | `410.833198` | `6.052071` | `0.263557` |
| `rho` | `0.5` | `393.493686` | `399.809479` | `410.689798` | `6.381184` | `0.279720` |
| `rho` | `0.8` | `392.137619` | `395.688684` | `399.724953` | `3.375277` | `0.283443` |
| `num_ants` | `5` | `406.008148` | `418.742693` | `448.873787` | `13.887542` | `0.068387` |
| `num_ants` | `10` | `392.501991` | `406.357264` | `420.037369` | `8.644158` | `0.132914` |
| `num_ants` | `20` | `393.493686` | `399.809479` | `410.689798` | `6.381184` | `0.264449` |
| `num_ants` | `40` | `392.501991` | `394.540314` | `401.068156` | `3.132803` | `0.624257` |

**Key Observations**:
- **`alpha`**: `alpha = 1.0` balances exploration and exploitation best (`399.81` mean); `alpha = 0.5` under-weights pheromone (`440.54`), while `alpha >= 2.0` causes premature convergence with higher variance (`std = 16.00–19.02`).
- **`beta`**: Increasing heuristic visibility weight from `1.0` to `3.0` improves mean length from `429.35` to `394.00` (lowest std `3.28`), with slight diminishing returns at `5.0` (`394.72`).
- **`rho`**: Higher evaporation (`rho = 0.8`) yields the lowest mean (`395.69`) and std (`3.38`) under the 30-iteration budget.
- **`num_ants`**: Larger colonies monotonically improve mean tour length (`418.74` -> `394.54`) and reduce variance (`13.89` -> `3.13`) at roughly linear runtime cost.

---

## 5. Instance D Blocked-Road Adaptation (`results/instance_d_comparison.csv`)

Instance D (`n = 28`) blocks the 3 shortest non-cycle edges of Instance B: `(1, 24)`, `(10, 22)`, and `(17, 24)`.

| Solver | Best Length | Mean Length | Penalty vs Instance B Mean (%) | Improvement vs NN (`start=0`) (%) |
| :--- | :---: | :---: | :---: | :---: |
| Nearest Neighbour (`start=0`) | `488.190689` | `488.190689` | — | `0.00%` |
| Nearest Neighbour Multi-start | `458.516674` | `458.516674` | — | `6.08%` |
| ACO (`use_2opt=False`) | `422.920070` | `428.676983` | `+7.54%` | `12.19%` |
| ACO+2-opt (`use_2opt=True`) | `422.555699` | `422.555699` | `+7.76%` | `13.44%` |

Both ACO and ACO+2-opt produced 100% valid Hamiltonian tours avoiding all blocked edges across all 20 runs, outperforming Nearest Neighbour Multi-start (`458.516674`) by `6.51%` (ACO) and `7.84%` (ACO+2-opt).
