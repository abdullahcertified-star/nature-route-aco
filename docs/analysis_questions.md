# Analysis Questions & Experimental Evidence (`PHASE_07`)

This document answers 12 core Design and Analysis of Algorithms (DAA) and experimental questions for **NatureRoute ACO**. Every quantitative claim is grounded directly in the executed benchmark artifacts under `results/` (`baselines_summary.csv`, `aco_summary.csv`, `two_opt_comparison.csv`, `sensitivity_summary.csv`, `convergence_histories.csv`, and `instance_d_comparison.csv`).

---

## Q1. Why is the Traveling Salesperson Problem (TSP) NP-hard, and why do exact solvers fail to scale to Instance C ($n = 75$)?

**Answer:**
The decision version of TSP ("does a Hamiltonian cycle of total length $\le K$ exist?") is NP-complete via a polynomial-time reduction from the Hamiltonian Cycle problem (Karp, 1972), making the optimization version NP-hard. Under the standard assumption $\text{P} \neq \text{NP}$, no polynomial-time exact algorithm exists.

In `src/natureroute/baselines/`, both exact solvers grow super-polynomially:
- **Brute Force** (`solve_brute_force`) evaluates $(n - 1)! / 2$ distinct undirected tours in $\Theta(n!)$ time and is guarded at `MAX_BRUTE_FORCE_CITIES = 12`. For $n = 75$, $(74)! / 2 \approx 1.65 \times 10^{107}$ tours would need to be checked.
- **Held-Karp DP** (`solve_held_karp`) reduces this to $\Theta(n^2 2^n)$ time and $\Theta(n 2^n)$ space, guarded at `MAX_HELD_KARP_CITIES = 20`. At $n = 75$, $2^{74} \approx 1.89 \times 10^{22}$ subset masks alone exceed physical memory and compute limits by many orders of magnitude.

**Experimental Evidence (`results/baselines_summary.csv`):**
- On `instance_a` ($n = 9$), Brute Force takes `0.030376 s` and Held-Karp takes `0.003146 s` to find the exact optimum `292.613601`. Both are infeasible on `instance_b` ($n = 28$) and `instance_c` ($n = 75$), motivating polynomial-time heuristics and metaheuristics.

---

## Q2. How does Held-Karp DP improve over Brute Force, and what becomes its primary bottleneck?

**Answer:**
Brute Force recomputes prefix path costs from scratch for every permutation, wasting exponential work on shared subpaths. Held-Karp exploits **optimal substructure**: any optimal Hamiltonian cycle starting at city `0` is composed of optimal paths over visited subsets $S \subseteq \{1, \dots, n - 1\}$ ending at each $j \in S$. By memoizing `dp[mask, j]`, it collapses $(n - 1)!$ permutations into $2^{n-1}(n - 1)$ DP states.

However, this trades time for **exponential memory** ($\Theta(n 2^n)$ space for `dp` and `parent` arrays). On `instance_a` ($n = 9$), Held-Karp allocates $2^8 \times 8 = 2{,}048$ DP states and runs `9.66x` faster than Brute Force (`0.003146 s` vs `0.030376 s`). At $n = 28$ (`instance_b`), `dp` + `parent` (`float64` + `int32` = 12 bytes/state) would require $27 \times 2^{27} \times 12 \approx 43.5\text{ GB}$ of RAM, making memory the immediate bottleneck before runtime.

---

## Q3. How close does ACO get to the exact global optimum on Instance A ($n = 9$), and how does it compare with Nearest Neighbour?

**Answer:**
Because `instance_a` ($n = 9$) has an exact Held-Karp optimum of `292.613601`, we can measure exact optimality gaps:

**Experimental Evidence (`results/baselines_summary.csv`, `results/aco_summary.csv`):**
- **Nearest Neighbour (`start=0`)**: `337.823150` (`+15.4503%` optimality gap, `0.000037 s`).
- **Nearest Neighbour Multi-start**: `308.577020` (`+5.4555%` optimality gap, `0.000259 s`).
- **Pure ACO (`use_2opt=False`, 20 runs)**: Best `292.613601` (`0.0000%` gap), Mean `293.191425` (`0.1975%` gap), Worst `298.391836` (`1.9747%` gap), Std Dev `1.778503`.
- **ACO+2-opt (`use_2opt=True`, 20 runs)**: Best, Mean, and Worst all equal `292.613601` (`0.0000%` gap, `0.000000` std dev across 20/20 runs).

Even pure ACO cuts the mean optimality gap from `5.4555%` (NN Multi-start) down to `0.1975%`, while ACO+2-opt achieves 100% exact optimality across all 20 independent seeds.

---

## Q4. Why does pure ACO underperform Nearest Neighbour Multi-start on Instance C ($n = 75$) under a 30-iteration budget, and how does 2-opt resolve this?

**Answer:**
On `instance_c` ($n = 75$), the search space has $74! / 2$ tours. With `num_ants = 20` and `num_iterations = 30`, pure ACO constructs only $20 \times 30 = 600$ probabilistic tours—too few iterations for global pheromone trails to fully sharpen over $75 \times 74 / 2 = 2{,}775$ undirected edges. Consequently, individual ant tours still contain local edge crossings.

**Experimental Evidence (`results/baselines_summary.csv`, `results/aco_summary.csv`, `results/two_opt_comparison.csv`):**
- **NN (`start=0`)**: `761.673886` (`0.001206 s`).
- **NN Multi-start**: `747.144257` (`0.095939 s`).
- **Pure ACO**: Best `712.618620`, Mean `753.033902`, Worst `793.771302`, Std Dev `22.794463` (mean is `0.79%` worse than NN Multi-start).
- **ACO+2-opt**: Best `660.280013`, Mean `664.893119`, Worst `670.185685`, Std Dev `3.118984`.

Adding `two_opt` eliminates local crossings on every constructed tour before pheromone deposit, improving mean tour quality by `11.6294%` over pure ACO (`11.01%` better than NN Multi-start) and reducing standard deviation by `86.3%` (`22.794463 -> 3.118984`).

---

## Q5. How does the pheromone exponent $\alpha$ affect ACO performance?

**Answer:**
The parameter $\alpha$ controls how strongly ants follow accumulated pheromone $\tau_{ij}^\alpha$ relative to heuristic visibility $\eta_{ij}^\beta$ in $p_{ij}^k \propto \tau_{ij}^\alpha \eta_{ij}^\beta$.

**Experimental Evidence (`results/sensitivity_summary.csv`, `instance_b`, `use_2opt=False`, 10 runs each):**
- `alpha = 0.5`: Mean `440.535464`, Best `421.691194`, Std Dev `11.518431`. Ants largely ignore pheromone memory, behaving like a noisy randomized greedy walk and failing to converge.
- `alpha = 1.0`: Mean `399.809479`, Best `393.493686`, Std Dev `6.381184` (**best mean and lowest variance**).
- `alpha = 2.0`: Mean `407.474154`, Best `392.137619`, Std Dev `16.003586`.
- `alpha = 3.0`: Mean `417.319747`, Best `392.137619`, Std Dev `19.024679`.

When $\alpha \ge 2.0$, early random tours receive amplified pheromone preference, causing **premature convergence** (stagnation) on suboptimal routes in some seeds, which raises mean length and triples standard deviation (`6.38 -> 19.02`).

---

## Q6. How does the heuristic visibility exponent $\beta$ affect ACO performance, and where do diminishing returns appear?

**Answer:**
The parameter $\beta$ weights local distance desirability $\eta_{ij}^\beta = (1 / d_{ij})^\beta$, biasing ants toward shorter edges from the very first iteration.

**Experimental Evidence (`results/sensitivity_summary.csv`, `instance_b`, `use_2opt=False`, 10 runs each):**
- `beta = 1.0`: Mean `429.349761`, Best `410.833198`, Std Dev `13.988569`.
- `beta = 2.0`: Mean `399.809479`, Best `393.493686`, Std Dev `6.381184`.
- `beta = 3.0`: Mean `394.003424`, Best `392.501991`, Std Dev `3.277499` (**best mean and lowest variance**).
- `beta = 5.0`: Mean `394.717570`, Best `392.501991`, Std Dev `4.499630`.

Increasing $\beta$ from `1.0` to `3.0` cuts mean tour length by `8.23%` and reduces standard deviation by `76.6%`. Beyond `beta = 3.0`, excessive greediness slightly degrades exploration (`394.00 -> 394.72` at `beta = 5.0`), showing diminishing returns.

---

## Q7. How does the evaporation rate $\rho$ govern the exploration–exploitation trade-off?

**Answer:**
In $\tau_{ij} \leftarrow (1 - \rho)\tau_{ij} + \sum_{k=1}^m \Delta \tau_{ij}^k$, $\rho \in (0, 1]$ controls how fast old pheromone decays. Small $\rho$ retains historical trails longer (slow forgetting, higher inertia), whereas larger $\rho$ discards stale trails quickly so newly discovered shorter tours dominate sooner.

**Experimental Evidence (`results/sensitivity_summary.csv`, `instance_b`, `use_2opt=False`, 10 runs each):**
- `rho = 0.1`: Mean `400.874913`, Std Dev `7.342310`.
- `rho = 0.3`: Mean `398.080362`, Std Dev `6.052071`.
- `rho = 0.5`: Mean `399.809479`, Std Dev `6.381184`.
- `rho = 0.8`: Mean `395.688684`, Best `392.137619`, Worst `399.724953`, Std Dev `3.375277`.

Under a short 30-iteration budget, `rho = 0.8` performs best because rapid evaporation clears early poor tours quickly, allowing the colony to lock onto high-quality edges within 30 iterations.

---

## Q8. How does colony size $m$ (`num_ants`) affect solution quality, variance, and runtime?

**Answer:**
Each iteration samples $m$ independent tours in $\Theta(m \cdot n^2)$ time. Increasing $m$ broadens per-iteration exploration and provides a stronger, less noisy pheromone gradient.

**Experimental Evidence (`results/sensitivity_summary.csv`, `instance_b`, `use_2opt=False`, 10 runs each):**

| `num_ants` ($m$) | Mean Length | Std Dev | Mean Runtime (s) | Runtime Ratio vs $m=5$ |
| :---: | :---: | :---: | :---: | :---: |
| `5` | `418.742693` | `13.887542` | `0.068387` | `1.00x` |
| `10` | `406.357264` | `8.644158` | `0.132914` | `1.94x` |
| `20` | `399.809479` | `6.381184` | `0.264449` | `3.87x` |
| `40` | `394.540314` | `3.132803` | `0.624257` | `9.13x` |

Mean tour length improves monotonically (`418.74 -> 394.54`) and standard deviation drops by `77.4%` (`13.89 -> 3.13`), while runtime scales approximately linearly with $m$ as predicted by $\Theta(T \cdot m \cdot n^2)$.

---

## Q9. Why does hybridizing ACO with 2-opt (`use_2opt=True`) reduce both tour length and variance, and what is its computational trade-off?

**Answer:**
Pure Ant System constructs tours edge-by-edge without lookahead, frequently leaving 2-edge crossings. `two_opt` performs first-improvement local search until a 2-optimal basin is reached, and ACO then deposits pheromone on those locally optimal tours. This **memetic synergy** combines ACO's global multi-start diversification with 2-opt's local uncrossing.

**Experimental Evidence (`results/two_opt_comparison.csv`, 20 paired runs per instance):**
- `instance_a` ($n=9$): Mean improves `0.1936%` (`293.19 -> 292.61`), `2` wins / `18` ties, `1.67x` runtime (`0.0404 s -> 0.0675 s`).
- `instance_b` ($n=28$): Mean improves `1.6087%` (`398.63 -> 392.14`), `20` wins / `0` ties, `3.54x` runtime (`0.2761 s -> 0.9767 s`), std dev drops `6.0111 -> 0.0000`.
- `instance_c` ($n=75$): Mean improves `11.6294%` (`753.03 -> 664.89`), `20` wins / `0` ties, `4.30x` runtime (`1.9381 s -> 8.3295 s`), std dev drops `22.7945 -> 3.1190`.
- `instance_d` ($n=28$, 3 blocked): Mean improves `1.4175%` (`428.68 -> 422.56`), `20` wins / `0` ties, `2.30x` runtime (`0.3629 s -> 0.8336 s`), std dev drops `4.5272 -> 0.0000`.

Across all 80 paired runs, ACO+2-opt never lost to pure ACO (`62` wins, `18` ties), at a modest `1.67x–4.30x` runtime overhead.

---

## Q10. How do ACO and 2-opt adapt to blocked-road constraints (Instance D), and what is the measured detour penalty?

**Answer:**
`instance_d` reuses `instance_b` ($n = 28$) while blocking its 3 shortest non-cycle edges: `(1, 24)`, `(10, 22)`, and `(17, 24)`. Both `solve_aco` and `two_opt` enforce feasibility structurally:
- `_build_heuristic_matrix` sets $\eta_{ij} = 0$ and `unblocked_mask[i, j] = False` for blocked edges, and `_construct_ant_tour` excludes blocked edges from `candidates` and checks the closing edge `(current, start_city)`.
- `two_opt` checks `if edge1 in blocked: continue` and `if edge2 in blocked: continue` before accepting any swap.

**Experimental Evidence (`results/instance_d_comparison.csv`):**
- **NN (`start=0`)**: `488.190689`.
- **NN Multi-start**: `458.516674` (`6.08%` better than NN `start=0`).
- **Pure ACO**: Best `422.920070`, Mean `428.676983` (`+7.54%` detour penalty vs `instance_b` ACO mean `398.634163`, `12.19%` better than NN `start=0`).
- **ACO+2-opt**: Best `422.555699`, Mean `422.555699` (`+7.76%` detour penalty vs `instance_b` ACO+2-opt mean `392.137619`, `13.44%` better than NN `start=0`).

100% of constructed tours across all 20 runs were valid Hamiltonian cycles avoiding all blocked edges.

---

## Q11. How does ACO convergence evolve over iterations $t = 1 \dots 30$, and how does 2-opt alter the convergence trajectory?

**Answer:**
In pure ACO, iteration 1 starts with uniform pheromone $\tau_0$, so ants rely purely on $\eta_{ij}^\beta$. Rapid pheromone reinforcement drives steep improvements during iterations $1 \dots 10$, followed by gradual refinement through iteration 30. With `use_2opt=True`, ants reach near-optimal or optimal basins immediately at iteration 1, and subsequent iterations refine remaining crossings on larger graphs.

**Experimental Evidence (`results/convergence_histories.csv`, `best_so_far_mean` across 20 runs):**

| Instance | Solver | Iter 1 Mean | Iter 10 Mean | Iter 30 Mean | Total Reduction (Iter 1 $\to$ 30) |
| :--- | :--- | :---: | :---: | :---: | :---: |
| `instance_a` | ACO | `313.328250` | `296.252417` | `293.191425` | `-6.43%` |
| `instance_a` | ACO+2-opt | `292.613601` | `292.613601` | `292.613601` | `0.00%` (optimal at Iter 1) |
| `instance_b` | ACO | `623.306108` | `413.995305` | `398.634163` | `-36.05%` |
| `instance_b` | ACO+2-opt | `392.137619` | `392.137619` | `392.137619` | `0.00%` (optimal basin at Iter 1) |
| `instance_c` | ACO | `1468.393375` | `795.552135` | `753.033902` | `-48.72%` |
| `instance_c` | ACO+2-opt | `690.287635` | `671.293703` | `664.893119` | `-3.68%` |
| `instance_d` | ACO | `663.161086` | `446.580611` | `428.676983` | `-35.36%` |
| `instance_d` | ACO+2-opt | `422.606728` | `422.555699` | `422.555699` | `-0.01%` |

On `instance_c`, pure ACO cuts tour length nearly in half (`1468.39 -> 753.03`) over 30 iterations, whereas ACO+2-opt starts at `690.29` (already `8.3%` better than pure ACO's final iteration 30) and steadily refines to `664.89`.

---

## Q12. What numerical stability and feasibility safeguards exist in `solve_aco`, and why are they necessary?

**Answer:**
Real-world graphs and IEEE-754 `float64` arithmetic can cause division-by-zero, overflow, underflow, or dead-end tours. `src/natureroute/aco.py` implements five explicit safeguards:
1. **Zero-distance clamping (`_ZERO_DIST_ETA = 1e12`)**: Prevents `1.0 / 0.0` `ZeroDivisionError` if two cities coincide.
2. **Overflow-safe edge weights (`_edge_weight`)**: Catches `OverflowError` for extreme $(\tau, \eta, \alpha, \beta)$ combinations and returns `math.inf`, while returning `0.0` if $\tau \le 0$ or $\eta \le 0$.
3. **Zero-weight roulette fallback (`_roulette_select`)**: If `sum(weights) <= 0.0` or non-finite, falls back to uniform random selection among feasible `candidates` so ants never stall on numerical underflow.
4. **Pheromone floor (`_MIN_PHEROMONE = 1e-15`) and length floor (`_MIN_TOUR_LENGTH = 1e-12`)**: After evaporation, unblocked edges are clamped with `np.maximum(tau[unblocked_mask], _MIN_PHEROMONE)` so repeated $(1 - \rho)$ multiplication never flushes trails to `0.0`, while `q / max(length, _MIN_TOUR_LENGTH)` prevents division by zero on zero-length tours.
5. **Dead-end & failure handling**: If an ant reaches a dead end (`not candidates` or blocked return edge), `_construct_ant_tour` returns `None` and the colony continues; if zero feasible tours occur across all $T$ iterations, `solve_aco` raises `NoValidTourError` rather than returning an invalid tour.
