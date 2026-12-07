# Tour Representation & Validation Specification

## 1. Canonical Tour Representation
All solvers and evaluation utilities in `natureroute` represent a TSP tour as a sequence of integer city indices:

```text
[v_0, v_1, ..., v_{n-1}, v_0]
```

- Total sequence length is `n + 1`, where `n = graph.num_cities`.
- `v_0` appears at both index `0` and index `-1` (closed Hamiltonian cycle).
- The prefix `tour[:-1]` is a permutation of `{0, 1, ..., n - 1}`.

## 2. Strict Validation Rules (`natureroute.tour.validate_tour`)
`validate_tour(tour, graph)` raises `TourValidationError` (a subclass of `ValueError`) if any of the following fail:
1. **Type & Sequence Check**: `tour` must be an iterable sequence of `int` (not `str`, `bytes`, or `bool`).
2. **Length Check**: `len(tour) == n + 1`.
3. **Bounds Check**: Every city index `v` satisfies `0 <= v < n`.
4. **Closure Check**: `tour[0] == tour[-1]`.
5. **Completeness & Uniqueness Check**: `tour[:-1]` contains no duplicate cities and visits all `n` cities (`set(tour[:-1]) == set(range(n))`).
6. **Blocked Edge Check**: For every consecutive step `(tour[i], tour[i + 1])` (`0 <= i < n`), `graph.is_edge_blocked(tour[i], tour[i + 1])` must be `False` (checked symmetrically for undirected edges `(u, v)` and `(v, u)`).

`is_valid_tour(tour, graph)` provides a boolean wrapper returning `True` when `validate_tour` succeeds and `False` when `TourValidationError` is raised.

## 3. Tour Length Calculation (`natureroute.tour.tour_length`)
- By default (`validate=True`), `tour_length(tour, graph)` validates the tour before computing its cost.
- Total length is computed in IEEE-754 `float64` as:
  $$L(\pi) = \sum_{i=0}^{n-1} d(\pi_i, \pi_{i+1})$$
  using `graph.distance_matrix[tour[i], tour[i + 1]]`.
