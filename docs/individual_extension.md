# Individual Extension: Blocked-Edge-Aware 2-Opt Local Search

## 1. Motivation
Standard Ant System (Dorigo et al., 1996) constructs tours probabilistically edge by edge, which can leave local edge crossings in early iterations or on larger instances. Pairing ACO with **2-opt local search** (`use_2opt=True` in `natureroute.aco.solve_aco`) forms a memetic hybrid that refines each feasible ant tour to a local optimum before pheromone deposition.

## 2. Algorithm (`natureroute.local_search.two_opt`)
Given a valid tour $\pi = [v_0, v_1, \dots, v_{n-1}, v_0]$:
1. For $n \le 3$, no 2-opt move can change the undirected Hamiltonian cycle, so the tour is returned immediately.
2. For $n \ge 4$, `two_opt` performs first-improvement passes over index pairs $(i, j)$ with $1 \le i < j \le n - 1$ (skipping the trivial full-cycle reversal $i = 1, j = n - 1$).
3. Reversing the sub-path $\pi[i : j+1]$ replaces edges $(a, b) = (\pi_{i-1}, \pi_i)$ and $(c, d) = (\pi_j, \pi_{j+1})$ with $(a, c)$ and $(b, d)$.
4. **Blocked-Edge Preservation**: Before computing the length delta, the move is rejected if either $(a, c)$ or $(b, d)$ is in `graph.blocked_edges`. Because all internal edges of $\pi[i : j+1]$ are undirected and already valid, tour feasibility is strictly preserved.
5. **Acceptance Criterion**: A move is accepted when:

$$\Delta = (d_{ac} + d_{bd}) - (d_{ab} + d_{cd}) < -\text{tol}$$

   with default `tol = 1e-12`. Passes repeat until a full scan yields no improving swap (or `max_passes` is reached).
6. Final output is verified via `validate_tour` and `tour_length`.

## 3. Integration with ACO
In `solve_aco(..., use_2opt=True)`:
- Each feasible ant tour is passed through `two_opt(tour, graph)` prior to updating `iter_best`, `best_so_far`, and depositing pheromones $\Delta \tau_{ij}^k = Q / L_k$.
- Setting `use_2opt=False` disables local search so pure Ant System can be benchmarked directly against the 2-opt-enhanced variant in `PHASE_05`.
