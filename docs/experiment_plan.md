# Experiment Plan (`PHASE_05`)

## 1. Objectives
1. Benchmark the implemented Ant System (`solve_aco`) with and without the individual 2-opt extension (`use_2opt=False` vs `use_2opt=True`) across all four canonical datasets (`instance_a`, `instance_b`, `instance_c`, `instance_d`).
2. Verify exact optimality on **Instance A** ($n = 9$) by computing the optimality gap against the exact Held-Karp and Brute Force optima.
3. Evaluate statistical stability across $\ge 20$ independent seeded runs on **Instance B** ($n = 28$) and **Instance C** ($n = 75$), as well as **Instance A** ($n = 9$) and **Instance D** ($n = 28$, 3 blocked edges).
4. Quantify the impact of the individual 2-opt local search extension via paired seed-matched comparisons on all four instances.
5. Conduct a one-factor-at-a-time (OFAT) parameter sensitivity study across $\alpha$, $\beta$, $\rho$, and `num_ants` ($m$) on **Instance B**.
6. Evaluate blocked-road adaptation on **Instance D** against unblocked **Instance B** and constrained Nearest Neighbour baselines.

---

## 2. Datasets & Baselines
All instances are loaded from `data/instance_{a,b,c,d}.json` (generated with `DEFAULT_SEED = 4014`, Euclidean 2D `float64` distances):

| Instance | Cities ($n$) | Blocked Edges | Exact Baselines | Heuristic Baselines |
| :--- | :---: | :---: | :--- | :--- |
| `instance_a` | 9 | 0 | Brute Force, Held-Karp | Nearest Neighbour (start=0), NN Multi-start |
| `instance_b` | 28 | 0 | — (infeasible) | Nearest Neighbour (start=0), NN Multi-start |
| `instance_c` | 75 | 0 | — (infeasible) | Nearest Neighbour (start=0), NN Multi-start |
| `instance_d` | 28 | 3 | — (infeasible) | Nearest Neighbour (start=0), NN Multi-start |

---

## 3. Stopping Rule & Baseline ACO Configuration
To ensure a fair, controlled comparison across instances and between `use_2opt=False` and `use_2opt=True`, every benchmark run uses the same fixed iteration and colony-size budget:
- **Colony size (`num_ants`, $m$)**: `20`
- **Iterations (`num_iterations`, $T$)**: `30` (yielding `600` ant tour constructions per run)
- **Pheromone exponent (`alpha`, $\alpha$)**: `1.0`
- **Visibility exponent (`beta`, $\beta$)**: `2.0`
- **Evaporation rate (`rho`, $\rho$)**: `0.5`
- **Deposit constant (`q`, $Q$)**: `100.0`
- **Initial pheromone (`tau_0`)**: `None` (automatic: $1 / (n \cdot \bar{d}_{\text{unblocked}})$)
- **Start city (`start_city`)**: `None` (each ant starts at a seeded random city)

---

## 4. Seed Schedule
All stochastic experiments use explicit, reproducible `numpy.random.default_rng(seed)` seeds:
- **Repeated Benchmark Runs ($R = 20$ runs per instance & 2-opt mode)**:
  - Seeds: `4014, 4015, ..., 4033` (`[4014 + i for i in range(20)]`).
  - Both `use_2opt=False` and `use_2opt=True` are evaluated on the exact same 20 seeds for paired comparison.
- **Parameter Sensitivity Runs ($R = 10$ runs per parameter level)**:
  - Seeds: `4100, 4101, ..., 4109` (`[4100 + i for i in range(10)]`).

---

## 5. Parameter Sensitivity Design (Instance B)
Sensitivity is evaluated on `instance_b` ($n = 28$) with `use_2opt=False` (to isolate pure ACO pheromone/visibility dynamics from 2-opt local search) and `num_iterations=30`, varying one parameter at a time from the baseline $(\alpha=1.0, \beta=2.0, \rho=0.5, m=20)$:

| Parameter | Tested Values | Baseline | Runs per Value |
| :--- | :--- | :---: | :---: |
| `alpha` ($\alpha$) | `0.5, 1.0, 2.0, 3.0` | `1.0` | 10 |
| `beta` ($\beta$) | `1.0, 2.0, 3.0, 5.0` | `2.0` | 10 |
| `rho` ($\rho$) | `0.1, 0.3, 0.5, 0.8` | `0.5` | 10 |
| `num_ants` ($m$) | `5, 10, 20, 40` | `20` | 10 |

Total sensitivity runs: $4 \times 4 \times 10 = 160$ runs.

---

## 6. Recorded Metrics & Output Artifacts
For every run, we record:
- `instance`, `use_2opt`, `seed`, `tour_length`, `runtime_seconds`, `tour`, `best_so_far_history`, `iteration_best_history`, `iteration_feasible_counts`.

Aggregated statistics computed from actual measured runs:
- **Best (min)**, **Mean**, **Worst (max)**, **Sample Standard Deviation (`ddof=1`)** of tour length.
- **Mean & Std Dev Runtime** (wall-clock `time.perf_counter()` in seconds).
- **Optimality Gap (%)** on Instance A:
  $$\text{Gap (\%)} = \frac{L - L^*}{L^*} \times 100$$
  where $L^*$ is the exact Held-Karp / Brute Force optimum.
- **2-opt Improvement (%)**:
  $$\text{Improvement (\%)} = \frac{L_{\text{no-2opt}} - L_{\text{2opt}}}{L_{\text{no-2opt}}} \times 100$$
- **Instance D Adaptation Penalty (%)** vs Instance B:
  $$\text{Penalty (\%)} = \frac{L_D - L_B}{L_B} \times 100$$

All raw per-run CSV/JSON files, convergence histories, and summary tables are saved under `results/`.
