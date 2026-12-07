"""Exact Brute-Force TSP solver with symmetry pruning and n <= 12 guard."""

from __future__ import annotations

import itertools
import math
import time

from natureroute.baselines import BaselineResult, NoValidTourError
from natureroute.graph import TSPGraph
from natureroute.tour import tour_length, validate_tour

MAX_BRUTE_FORCE_CITIES = 12


def _build_effective_matrix(graph: TSPGraph) -> list[list[float]]:
    """Build an n x n list-of-lists distance table with math.inf on blocked edges."""
    n = graph.num_cities
    dist = graph.distance_matrix
    eff: list[list[float]] = [
        [float(dist[i, j]) for j in range(n)] for i in range(n)
    ]
    for u, v in graph.blocked_edges:
        eff[u][v] = math.inf
        eff[v][u] = math.inf
    return eff


def solve_brute_force(graph: TSPGraph) -> BaselineResult:
    """Find a globally optimal TSP tour by exhaustive permutation search.

    Fixes city ``0`` as the tour origin and evaluates permutations of
    ``{1, ..., n - 1}``. Because ``TSPGraph`` distances and blocked edges are
    symmetric/undirected, reverse-duplicate tours are pruned by requiring
    ``perm[0] <= perm[-1]``, halving the search space to ``(n - 1)! / 2`` for
    ``n >= 3``.

    Args:
        graph: Target ``TSPGraph`` instance with ``num_cities <= 12``.

    Returns:
        ``BaselineResult`` containing the optimal tour, exact length, and runtime.

    Raises:
        ValueError: If ``graph.num_cities > 12``.
        NoValidTourError: If no feasible Hamiltonian tour exists.
    """
    n = graph.num_cities
    if n > MAX_BRUTE_FORCE_CITIES:
        raise ValueError(
            f"Brute-force solver enforces n <= {MAX_BRUTE_FORCE_CITIES}, got n={n}."
        )

    t0 = time.perf_counter()

    if n == 1:
        tour = [0, 0]
        validate_tour(tour, graph)
        elapsed = time.perf_counter() - t0
        return BaselineResult(
            algorithm="brute_force",
            tour=tour,
            length=tour_length(tour, graph, validate=False),
            runtime_seconds=elapsed,
            metadata={"permutations_evaluated": 1},
        )

    eff = _build_effective_matrix(graph)
    best_length = math.inf
    best_perm: tuple[int, ...] | None = None
    evaluated = 0

    for perm in itertools.permutations(range(1, n)):
        # Symmetric TSP: [0, perm[0], ..., perm[-1], 0] has identical cost to its reverse.
        if n >= 3 and perm[0] > perm[-1]:
            continue

        evaluated += 1
        total = eff[0][perm[0]]
        if math.isinf(total):
            continue

        feasible = True
        for idx in range(len(perm) - 1):
            w = eff[perm[idx]][perm[idx + 1]]
            if math.isinf(w):
                feasible = False
                break
            total += w

        if not feasible:
            continue

        ret = eff[perm[-1]][0]
        if math.isinf(ret):
            continue
        total += ret

        if total < best_length:
            best_length = total
            best_perm = perm

    if best_perm is None or not math.isfinite(best_length):
        raise NoValidTourError(
            f"No valid Hamiltonian tour exists for graph '{graph.name}'."
        )

    tour = [0, *best_perm, 0]
    validate_tour(tour, graph)
    exact_length = tour_length(tour, graph, validate=False)
    elapsed = time.perf_counter() - t0

    return BaselineResult(
        algorithm="brute_force",
        tour=tour,
        length=exact_length,
        runtime_seconds=elapsed,
        metadata={"permutations_evaluated": evaluated},
    )
