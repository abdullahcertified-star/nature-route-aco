# Brute Force TSP Solver

## Overview
The Brute Force solver (`natureroute.baselines.brute_force.solve_brute_force`) computes the globally optimal Hamiltonian cycle by exhaustively evaluating all feasible permutations of cities.

## Algorithm & Optimizations
1. **Fixed Origin**: City `0` is fixed as the start and end vertex, reducing the search space from $n!$ to $(n - 1)!$.
2. **Symmetry Pruning**: Because `TSPGraph` represents symmetric Euclidean distances and undirected blocked edges, a tour $[0, v_1, \dots, v_{n-1}, 0]$ has the exact same cost and feasibility as its reverse $[0, v_{n-1}, \dots, v_1, 0]$. For $n \ge 3$, permutations with $v_1 > v_{n-1}$ are skipped, halving the search space to $(n - 1)! / 2$.
3. **Blocked Edge Handling**: Blocked edges are assigned `math.inf` in an effective distance table; any partial tour encountering a blocked edge is aborted immediately.

## Complexity & Guard
- **Time Complexity**: $O(n!)$ (specifically $\frac{(n - 1)!}{2}$ tours of length $n$ for $n \ge 3$).
- **Space Complexity**: $O(n^2)$ for the effective distance table.
- **Size Guard**: Enforces `n <= 12` (`MAX_BRUTE_FORCE_CITIES = 12`). Calling `solve_brute_force` on a graph with $n > 12$ raises `ValueError`.

## API
- `solve_brute_force(graph: TSPGraph) -> BaselineResult`
- Raises `ValueError` if $n > 12$, and `NoValidTourError` if no feasible Hamiltonian tour exists.
