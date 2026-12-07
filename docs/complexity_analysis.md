# Algorithmic Complexity Analysis (`PHASE_07`)

This document presents a formal Design and Analysis of Algorithms (DAA) complexity analysis for every solver implemented in `src/natureroute/`: Brute Force, Held-Karp Dynamic Programming, Nearest Neighbour (single-start and multi-start), Ant Colony Optimization (Ant System), and the 2-opt local search extension. All bounds are derived directly from the implemented control flow and verified against the empirical timings recorded in `results/baselines_summary.csv` and `results/aco_summary.csv`.

---

## 1. Asymptotic Notation & Case Definitions

Let $n = |V|$ denote the number of cities in `TSPGraph`, $m$ the number of ants (`num_ants`), $T$ the number of ACO iterations (`num_iterations`), and $P$ the number of full neighborhood passes performed by `two_opt`.

- **Big-$O$ ($O(f)$)**: Asymptotic upper bound; $g(n) \in O(f(n))$ if $\exists\, c > 0, n_0$ such that $0 \le g(n) \le c\,f(n)$ for all $n \ge n_0$.
- **Big-$\Omega$ ($\Omega(f)$)**: Asymptotic lower bound; $g(n) \in \Omega(f(n))$ if $\exists\, c > 0, n_0$ such that $0 \le c\,f(n) \le g(n)$ for all $n \ge n_0$.
- **Big-$\Theta$ ($\Theta(f)$)**: Tight asymptotic bound; $g(n) \in \Theta(f(n))$ iff $g(n) \in O(f(n))$ and $g(n) \in \Omega(f(n))$.
- **Best / Average / Worst Case**:
  - **Best Case**: Minimum work over all valid inputs of size $n$ (e.g., sparse/blocked graphs causing early termination, or an already locally optimal tour for 2-opt).
  - **Average Case**: Expected work over typical 2D Euclidean instances (complete or lightly constrained graphs).
  - **Worst Case**: Maximum work over all valid inputs of size $n$.

---

## 2. Brute Force (`solve_brute_force`)

**Implementation**: `src/natureroute/baselines/brute_force.py` (enforces `MAX_BRUTE_FORCE_CITIES = 12`).

### Derivation
1. **Effective Matrix Construction (`_build_effective_matrix`)**: Copies the $n \times n$ `distance_matrix` and marks blocked edges as `math.inf`: $\Theta(n^2)$ time and $\Theta(n^2)$ space.
2. **Permutation Enumeration**: Fixes city `0` and iterates `itertools.permutations(range(1, n))`, which yields $(n - 1)!$ permutations.
3. **Symmetry Pruning**: For $n \ge 3$, `if perm[0] > perm[-1]: continue` skips exact reverse duplicates in $O(1)$ time, leaving $(n - 1)! / 2$ candidate tours.
4. **Tour Cost Evaluation**: For each unpruned tour, sums up to $n$ edge weights (`eff[0][perm[0]]`, $n - 2$ internal edges, and `eff[perm[-1]][0]`), breaking early if `math.isinf(w)`.

### Case Analysis ($n \ge 3$)
- **Best Case — $\Omega((n - 1)!)$**: Even if every edge incident to city `0` is blocked so every tour aborts at `eff[0][perm[0]]` in $O(1)$ time, `itertools.permutations(range(1, n))` still generates and inspects all $(n - 1)!$ permutations. (For $n = 1$, returns in $O(1)$.)
- **Average Case — $\Theta(n!)$**: On complete or lightly constrained Euclidean graphs, all $(n - 1)! / 2$ unpruned tours are feasible and each requires $n$ additions: $\frac{(n-1)!}{2} \cdot n = \frac{n!}{2} \in \Theta(n!)$.
- **Worst Case — $\Theta(n!)$**: Complete unblocked graph where all $(n - 1)! / 2$ unpruned tours are evaluated to completion: $\Theta(n!)$.
- **Space Complexity — $\Theta(n^2)$**: Stores the $n \times n$ `eff` matrix and $O(n)$ auxiliary state for the current/best permutation (`itertools.permutations` streams lazily in $O(n)$ space).

---

## 3. Held-Karp Bitmask Dynamic Programming (`solve_held_karp`)

**Implementation**: `src/natureroute/baselines/held_karp.py` (enforces `MAX_HELD_KARP_CITIES = 20`).

### Derivation
1. **State Space**: Fixes city `0` as origin and encodes visited subsets of $\{1, \dots, n - 1\}$ as bitmasks `mask` $\in [0, 2^{n-1})$. Allocates `dp` (`float64`) and `parent` (`int32`) of shape $(2^{n-1}) \times (n - 1)$, requiring $\Theta(n 2^n)$ space and initialization time.
2. **Base Cases**: Initializes $n - 1$ single-city masks `dp[1 << j, j] = eff[0][j + 1]` in $\Theta(n)$ time.
3. **DP Transitions**: For each mask with popcount $k = |\text{active\_bits}| \ge 2$:
   - Extracts `active_bits` in $\Theta(n)$ time per mask: $\Theta(n 2^n)$ total.
   - Iterates over $k$ choices of last city $j$ and $k - 1$ choices of predecessor $i \neq j$. Across all masks of size $k$, the exact transition count is:
     $$\sum_{k=2}^{n-1} \binom{n-1}{k} k(k - 1) = (n - 1)(n - 2)\, 2^{n-3} \in \Theta(n^2 2^n)$$
4. **Tour Closing & Reconstruction**: Scans $n - 1$ endpoints at `full_mask` in $\Theta(n)$ time and follows `parent` pointers for $n - 1$ steps in $\Theta(n)$ time.

### Case Analysis ($n \ge 2$)
- **Best / Average / Worst Case — $\Theta(n^2 2^n)$**: Unlike brute force, Held-Karp visits every mask `1 .. (1 << (n - 1)) - 1` and evaluates all $(j, i)$ pairs in `active_bits` regardless of edge weights or blocked edges (blocked edges only trigger `continue` inside the inner $O(1)$ body). Hence time is strictly $\Theta(n^2 2^n)$ in all cases.
- **Space Complexity — $\Theta(n 2^n)$**: Dominated by `dp` and `parent` tables of size $(n - 1) 2^{n-1}$ (plus $\Theta(n^2)$ for `eff`).

---

## 4. Nearest Neighbour (`solve_nearest_neighbour` & Multi-Start)

**Implementation**: `src/natureroute/baselines/nearest_neighbour.py`.

### Single-Start Derivation (`solve_nearest_neighbour`)
- Initializes `visited` of size $n$ in $\Theta(n)$ time.
- Performs $n - 1$ greedy steps. At each step, scans `for candidate in range(n)` checking `visited[candidate]` and `graph.is_edge_blocked(current, candidate)` in $O(1)$ via set lookup, taking $n$ iterations per step.
- Total loop work when feasible: $(n - 1) \cdot n = \Theta(n^2)$.

### Case Analysis — Single-Start
- **Best Case — $\Omega(n)$**: If all $n - 1$ edges out of `start_city` are blocked, the first step scans $n$ candidates, finds `best_next == -1`, and raises `NoValidTourError` in $\Theta(n)$ time. (On any feasible instance, it always executes all $n - 1$ steps and takes $\Theta(n^2)$.)
- **Average / Worst Case — $\Theta(n^2)$**: Scans $n$ candidates for each of $n - 1$ steps.
- **Space Complexity — $\Theta(n^2)$**: Reads `graph.distance_matrix` ($\Theta(n^2)$) with $\Theta(n)$ auxiliary space for `visited` and `tour`.

### Multi-Start Derivation (`solve_nearest_neighbour_multistart`)
- Calls `solve_nearest_neighbour(graph, start_city=s)` for every $s \in \{0, \dots, n - 1\}$:
  - **Best Case**: $\Omega(n^2)$ (all $n$ starts abort at step 1 in $\Theta(n)$ each).
  - **Average / Worst Case**: $\Theta(n^3)$ ($n$ starts $\times \Theta(n^2)$ per start).
  - **Space Complexity**: $\Theta(n^2)$ (reuses the graph; auxiliary space $\Theta(n)$).

---

## 5. Ant Colony Optimization — Ant System (`solve_aco`)

**Implementation**: `src/natureroute/aco.py`.

### Step-by-Step Derivation
1. **Preprocessing**:
   - `_build_heuristic_matrix`: Double loop over $i < j$ computes $\eta_{ij} = 1 / d_{ij}$ and `unblocked_mask` in $\Theta(n^2)$ time and space.
   - `_default_tau_0` and `tau` initialization: $\Theta(n^2)$ time and space.
2. **Outer Loop ($T$ iterations)**:
   - **Ant Construction ($m$ ants per iteration)**: Each ant performs $n - 1$ construction steps (`_construct_ant_tour`). At step $t \in \{1, \dots, n-1\}$:
     - Builds `candidates` by scanning all $n$ cities in $\Theta(n)$ time.
     - Computes `weights` ($\tau_{ij}^\alpha \eta_{ij}^\beta$) for $n - t$ candidates in $\Theta(n - t)$ time.
     - Runs `_roulette_select` in $\Theta(n - t)$ time.
     - Total per feasible ant: $\sum_{t=1}^{n-1} \Theta(n) = \Theta(n^2)$. Across $m$ ants: $\Theta(m \cdot n^2)$.
   - **Tour Length Evaluation** (`use_2opt=False`): `tour_length` sums $n$ edges in $\Theta(n)$ per ant, or $\Theta(m \cdot n)$ per iteration.
   - **Global Pheromone Evaporation**: `tau[unblocked_mask] *= 1.0 - rho` and `np.maximum(...)` touch all $O(n^2)$ entries of the $n \times n$ matrix in $\Theta(n^2)$ time.
   - **Global Pheromone Deposit**: Iterates over up to $m$ feasible tours, updating $n$ undirected edges per tour in $\Theta(m \cdot n)$ time.

### Case Analysis (Pure ACO, `use_2opt=False`)
- **Best Case — $\Omega(T \cdot (m \cdot n + n^2))$**: If every ant hits a dead end at step 1 on a heavily blocked graph, each ant spends $\Theta(n)$ time, while evaporation still scans $\Theta(n^2)$ per iteration. (On any instance where ants complete tours, best = average = worst = $\Theta(T \cdot m \cdot n^2)$.)
- **Average / Worst Case — $\Theta(T \cdot m \cdot n^2)$**: Since $m \ge 1$, $m \cdot n^2$ dominates $n^2$ and $m \cdot n$, giving $\Theta(T \cdot m \cdot n^2)$ total time.
- **Space Complexity — $\Theta(n^2 + m \cdot n + T)$**: $\Theta(n^2)$ for `distance_matrix`, `eta`, `tau`, and `unblocked_mask`; $O(m \cdot n)$ for storing `ant_solutions` in one iteration; $O(T)$ for convergence histories (`best_so_far_history`, `iteration_best_history`, `iteration_feasible_counts`). Under the standard setting $m = \Theta(n)$ and $T = O(n)$, space is $\Theta(n^2)$.

---

## 6. 2-Opt Local Search & Hybrid ACO+2-opt (`two_opt`)

**Implementation**: `src/natureroute/local_search.py`.

### Derivation
- Each pass scans pairs $(i, j)$ with $1 \le i < j \le n - 1$ (excluding $(1, n - 1)$), totaling $\frac{(n - 1)(n - 2)}{2} - 1 = \Theta(n^2)$ candidate edge-swap checks.
- Blocked-edge checks and $\Delta L$ computation are $O(1)$ per pair. When an improving move ($\Delta < -\text{tol}$) is accepted, `current[i : j + 1] = reversed(...)` takes $O(j - i) \le O(n)$ time.
- Let $P \ge 1$ be the number of passes until local optimality (or `max_passes`), and $S$ the total number of swaps accepted.
  - **Best Case — $\Theta(n^2)$**: Input tour is already 2-optimal; 1 pass scans $\Theta(n^2)$ pairs with $0$ swaps and terminates.
  - **Average Case (2D Euclidean) — $O(P \cdot n^2)$**: Empirically $P$ is small (typically a few passes) and $S = O(n)$, so runtime scales polynomially as $O(P \cdot n^2)$.
  - **Worst Case**: On general weighted graphs, 2-opt can theoretically take $2^{\Omega(n)}$ swaps before reaching a local optimum (though smoothed complexity on perturbed Euclidean instances is polynomial). Bounding `max_passes` caps worst-case runtime at $O(\text{max\_passes} \cdot n^3)$ (including reversals) or $O(\text{max\_passes} \cdot n^2)$ swaps-amortized.
- **Hybrid ACO+2-opt (`use_2opt=True`)**: Applies `two_opt` to each of the $m$ feasible ant tours in every iteration $T$, yielding total time $O(T \cdot m \cdot P \cdot n^2)$ in average practice (with the same $\Theta(n^2 + m \cdot n + T)$ space complexity).

---

## 7. Summary Comparison & Empirical Scaling

### Theoretical Complexity Summary

| Algorithm | Best Case Time | Average Case Time | Worst Case Time | Space Complexity | Exact? |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Brute Force** (`n <= 12`) | $\Omega((n-1)!)$ | $\Theta(n!)$ | $\Theta(n!)$ | $\Theta(n^2)$ | Yes |
| **Held-Karp DP** (`n <= 20`) | $\Theta(n^2 2^n)$ | $\Theta(n^2 2^n)$ | $\Theta(n^2 2^n)$ | $\Theta(n 2^n)$ | Yes |
| **Nearest Neighbour (1-start)** | $\Omega(n)$ | $\Theta(n^2)$ | $\Theta(n^2)$ | $\Theta(n^2)$ | No |
| **Nearest Neighbour (Multi)** | $\Omega(n^2)$ | $\Theta(n^3)$ | $\Theta(n^3)$ | $\Theta(n^2)$ | No |
| **ACO (Ant System)** | $\Omega(T(mn + n^2))$ | $\Theta(T m n^2)$ | $\Theta(T m n^2)$ | $\Theta(n^2 + mn + T)$ | No |
| **ACO + 2-opt** | $\Theta(T m n^2)$ | $O(T m P n^2)$ | $O(T m \cdot 2^{O(n)})$* | $\Theta(n^2 + mn + T)$ | No |

*\*Unbounded `max_passes` theoretical worst case for 2-opt; smoothed/empirical runtime is low-degree polynomial.*

### Empirical Runtime Verification (`results/baselines_summary.csv` & `results/aco_summary.csv`)

With $m = 20$ and $T = 30$ held constant across Instances A ($n = 9$), B ($n = 28$), and C ($n = 75$):

| Instance | $n$ | $(n / 9)^2$ | ACO Mean Time (s) | ACO Time Ratio vs A | ACO+2-opt Mean Time (s) | 2-opt Overhead | NN Multi-start Time (s) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `instance_a` | 9 | `1.00x` | `0.040369` | `1.00x` | `0.067458` | `1.67x` | `0.000259` |
| `instance_b` | 28 | `9.68x` | `0.276149` | `6.84x` | `0.976711` | `3.54x` | `0.005415` |
| `instance_c` | 75 | `69.44x` | `1.938135` | `48.01x` | `8.329520` | `4.30x` | `0.095939` |

- Moving from $n = 28$ (`instance_b`) to $n = 75$ (`instance_c`), $(75 / 28)^2 = 7.17\times$, and measured pure ACO runtime scales by $1.938135 / 0.276149 = 7.02\times$, matching the $\Theta(T m n^2)$ prediction closely (the slight sub-quadratic factor from $n=9$ to $n=28$ reflects fixed Python loop/RNG overhead at small $n$).
- For `num_ants` sensitivity on `instance_b` ($n=28, T=30$), runtime scales linearly with $m$: `0.068387 s` ($m=5$), `0.132914 s` ($m=10$, `1.94x`), `0.264449 s` ($m=20$, `3.87x`), and `0.624257 s` ($m=40$, `9.13x`).
- For `instance_a` ($n=9$), Held-Karp (`0.003146 s`) is `9.66x` faster than Brute Force (`0.030376 s`), reflecting $n^2 2^n$ vs $n!$ even at $n = 9$.
