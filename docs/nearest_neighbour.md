# Greedy Nearest Neighbour Heuristic

## Overview
The Nearest Neighbour solver (`natureroute.baselines.nearest_neighbour`) is a fast, deterministic constructive heuristic for the Traveling Salesperson Problem.

## Algorithm
1. Start at `start_city` (default `0`) and mark it visited.
2. At each step from `current`, select the unvisited city `candidate` reachable via an unblocked edge `(current, candidate)` with minimum Euclidean distance `distance_matrix[current, candidate]`. Ties are broken deterministically by smallest city index.
3. If no unvisited unblocked neighbor exists before all $n$ cities are visited, raise `NoValidTourError`.
4. After visiting all $n$ cities, verify that the return edge `(current, start_city)` is not blocked; if blocked, raise `NoValidTourError`. Otherwise append `start_city` to close the tour.

A multi-start variant (`solve_nearest_neighbour_multistart`) evaluates all $n$ starting cities and returns the shortest feasible tour found.

## Complexity
- **Single-Start (`solve_nearest_neighbour`)**: $O(n^2)$ time, $O(n)$ auxiliary space.
- **Multi-Start (`solve_nearest_neighbour_multistart`)**: $O(n^3)$ time, $O(n)$ auxiliary space.

## API
- `solve_nearest_neighbour(graph: TSPGraph, start_city: int = 0) -> BaselineResult`
- `solve_nearest_neighbour_multistart(graph: TSPGraph) -> BaselineResult`
