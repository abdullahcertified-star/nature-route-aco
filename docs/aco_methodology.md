# Ant Colony Optimization (Ant System) Methodology

## 1. Overview
`natureroute.aco` implements discrete **Ant System (AS)** from scratch (`dorigo1992optimization`, `dorigo1996ant`) for the Symmetric Traveling Salesperson Problem (STSP), with full support for blocked edges, explicit `numpy.random.Generator` seeding, numerical safety guards, and per-iteration convergence tracking.

## 2. Algorithmic Components

### 2.1 Heuristic Visibility ($\eta$)
For every unblocked off-diagonal edge $(i, j)$ ($i \neq j$), heuristic visibility is defined as:

$$\eta_{ij} = \begin{cases} 1 / d_{ij} & \text{if } d_{ij} > 0 \\ 10^{12} & \text{if } d_{ij} = 0 \end{cases}$$

Blocked edges and self-loops ($i = j$) receive $\eta_{ij} = 0$ and $\tau_{ij} = 0$, ensuring zero probability of selection.

### 2.2 Initial Pheromone ($\tau_0$)
When `tau_0` is not explicitly provided, all unblocked off-diagonal edges are initialized to:

$$\tau_0 = \frac{1}{n \cdot \bar{d}_{\text{unblocked}}}$$

where $\bar{d}_{\text{unblocked}}$ is the mean Euclidean distance across unblocked off-diagonal edges (defaulting to `1.0` if $n \le 1$ or all distances are zero).

### 2.3 State Transition & Roulette-Wheel Selection
At city $i$, ant $k$ constructs its feasible neighborhood $\mathcal{N}_i^k$ of unvisited cities $j$ such that $(i, j)$ is not blocked. Each candidate $j \in \mathcal{N}_i^k$ is assigned weight:

$$w_{ij}^k = [\tau_{ij}]^\alpha [\eta_{ij}]^\beta$$

Next-city selection uses fitness-proportionate **roulette-wheel selection** over $w_{ij}^k$.
- **Zero-total / overflow safety**: If $\sum_{j \in \mathcal{N}_i^k} w_{ij}^k \le 0$ or is non-finite (e.g., due to extreme $\alpha, \beta$ exponents), selection falls back uniformly over $\mathcal{N}_i^k$.
- **Dead-end / return-edge handling**: If $\mathcal{N}_i^k = \emptyset$ before visiting all $n$ cities, or if the closing edge $(v_{n-1}, v_0)$ is blocked, the ant's partial tour is discarded as infeasible. If no ant completes a valid tour across all iterations, `NoValidTourError` is raised.

### 2.4 Global Pheromone Update
After all $m$ ants in an iteration finish tour construction (and optional 2-opt refinement):
1. **Evaporation**: $\tau_{ij} \leftarrow (1 - \rho)\,\tau_{ij}$ for all unblocked off-diagonal edges ($\rho \in (0, 1]$).
2. **Deposit**: Each feasible ant tour $k$ of length $L_k$ deposits $\Delta \tau_{ij}^k = Q / \max(L_k, 10^{-12})$ symmetrically onto every edge $(i, j)$ in its tour.
3. **Underflow Floor**: Unblocked off-diagonal entries are clamped to at least $10^{-15}$ to prevent total numerical underflow.

## 3. Complexity & Convergence History
- **Time Complexity**: $O(T \cdot m \cdot n^2)$ for tour construction across $T$ iterations and $m$ ants (plus 2-opt cost when `use_2opt=True`).
- **Space Complexity**: $O(n^2)$ for the distance, visibility, and pheromone matrices.
- **Diagnostics**: `ACOResult` records `best_so_far_history`, `iteration_best_history`, and `iteration_feasible_counts` for every iteration $1, \dots, T$.

## References
See [references.bib](file:///D:/CCP%20aLGO/nature-route-aco/docs/references.bib) (`dorigo1992optimization`, `dorigo1996ant`).
