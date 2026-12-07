# Held-Karp Dynamic Programming Solver

## Overview
The Held-Karp solver (`natureroute.baselines.held_karp.solve_held_karp`) implements the classic Bellman-Held-Karp bitmask dynamic programming algorithm to find a globally optimal TSP tour in exponential—rather than factorial—time.

## Recurrence & State Representation
City `0` is fixed as the origin. Subsets $S \subseteq \{1, \dots, n - 1\}$ are encoded as $(n - 1)$-bit integer masks, where city $v \in \{1, \dots, n - 1\}$ corresponds to bit $v - 1$.

Let $\text{dp}[S, j]$ be the minimum cost of a simple path starting at city $0$, visiting all cities in $S$, and ending at city $v = j + 1$:

- **Base Case**:
  $$\text{dp}[\{j\}, j] = d_{\text{eff}}(0, j + 1)$$
- **Transition**:
  $$\text{dp}[S, j] = \min_{i \in S \setminus \{j\}} \left( \text{dp}[S \setminus \{j\}, i] + d_{\text{eff}}(i + 1, j + 1) \right)$$
- **Tour Closure**:
  $$L^* = \min_{j \in \{0, \dots, n - 2\}} \left( \text{dp}[V \setminus \{0\}, j] + d_{\text{eff}}(j + 1, 0) \right)$$

Blocked edges have effective distance $d_{\text{eff}}(u, v) = \infty$. Parent indices are stored in a companion `parent[mask, j]` array (`int32`) to reconstruct the optimal tour in $O(n)$ time.

## Complexity & Guard
- **Time Complexity**: $O(n^2 2^n)$
- **Space Complexity**: $O(n 2^n)$
- **Size Guard**: Enforces `n <= 20` (`MAX_HELD_KARP_CITIES = 20`). Calling `solve_held_karp` on a graph with $n > 20$ raises `ValueError`.

## API
- `solve_held_karp(graph: TSPGraph) -> BaselineResult`
- Raises `ValueError` if $n > 20$, and `NoValidTourError` if no feasible Hamiltonian tour exists.
