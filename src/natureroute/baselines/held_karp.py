"""Exact Held-Karp bitmask Dynamic Programming TSP solver with n <= 20 guard."""

from __future__ import annotations

import math
import time

import numpy as np

from natureroute.baselines import BaselineResult, NoValidTourError
from natureroute.baselines.brute_force import _build_effective_matrix
from natureroute.graph import TSPGraph
from natureroute.tour import tour_length, validate_tour

MAX_HELD_KARP_CITIES = 20


def solve_held_karp(graph: TSPGraph) -> BaselineResult:
    """Find a globally optimal TSP tour using Held-Karp bitmask DP.

    Fixes city ``0`` as the tour origin and encodes visited subsets of
    ``{1, ..., n - 1}`` as ``(n - 1)``-bit masks.

    Complexity:
        - Time: :math:`O(n^2 2^n)`
        - Space: :math:`O(n 2^n)`

    Args:
        graph: Target ``TSPGraph`` instance with ``num_cities <= 20``.

    Returns:
        ``BaselineResult`` containing the optimal tour, exact length, and runtime.

    Raises:
        ValueError: If ``graph.num_cities > 20``.
        NoValidTourError: If no feasible Hamiltonian tour exists.
    """
    n = graph.num_cities
    if n > MAX_HELD_KARP_CITIES:
        raise ValueError(
            f"Held-Karp solver enforces n <= {MAX_HELD_KARP_CITIES}, got n={n}."
        )

    t0 = time.perf_counter()

    if n == 1:
        tour = [0, 0]
        validate_tour(tour, graph)
        elapsed = time.perf_counter() - t0
        return BaselineResult(
            algorithm="held_karp",
            tour=tour,
            length=tour_length(tour, graph, validate=False),
            runtime_seconds=elapsed,
            metadata={"dp_states": 1},
        )

    eff = _build_effective_matrix(graph)
    size = n - 1
    num_masks = 1 << size

    dp = np.full((num_masks, size), np.inf, dtype=np.float64)
    parent = np.full((num_masks, size), -1, dtype=np.int32)

    # Base cases: paths [0 -> (j + 1)] for single-city subsets.
    for j in range(size):
        dp[1 << j, j] = eff[0][j + 1]

    # Precompute bit indices per mask? Iterating bits directly is O(n) per mask.
    for mask in range(1, num_masks):
        # Skip single-bit masks (already initialized in base case).
        if mask & (mask - 1) == 0:
            continue

        # Collect active bit positions in this mask once.
        active_bits = [b for b in range(size) if (mask >> b) & 1]
        for j in active_bits:
            prev_mask = mask ^ (1 << j)
            v = j + 1
            best_val = math.inf
            best_prev = -1

            for i in active_bits:
                if i == j:
                    continue
                prev_cost = float(dp[prev_mask, i])
                if math.isinf(prev_cost):
                    continue
                edge_cost = eff[i + 1][v]
                if math.isinf(edge_cost):
                    continue
                cand = prev_cost + edge_cost
                if cand < best_val:
                    best_val = cand
                    best_prev = i

            dp[mask, j] = best_val
            parent[mask, j] = best_prev

    full_mask = num_masks - 1
    best_total = math.inf
    best_last_j = -1

    for j in range(size):
        path_cost = float(dp[full_mask, j])
        if math.isinf(path_cost):
            continue
        ret_cost = eff[j + 1][0]
        if math.isinf(ret_cost):
            continue
        total = path_cost + ret_cost
        if total < best_total:
            best_total = total
            best_last_j = j

    if best_last_j == -1 or not math.isfinite(best_total):
        raise NoValidTourError(
            f"No valid Hamiltonian tour exists for graph '{graph.name}'."
        )

    # Reconstruct optimal tour via parent pointers.
    rev_path: list[int] = []
    curr_j = best_last_j
    curr_mask = full_mask
    while curr_j != -1:
        rev_path.append(curr_j + 1)
        prev_j = int(parent[curr_mask, curr_j])
        curr_mask ^= 1 << curr_j
        curr_j = prev_j

    tour = [0, *reversed(rev_path), 0]
    validate_tour(tour, graph)
    exact_length = tour_length(tour, graph, validate=False)
    elapsed = time.perf_counter() - t0

    return BaselineResult(
        algorithm="held_karp",
        tour=tour,
        length=exact_length,
        runtime_seconds=elapsed,
        metadata={"dp_states": int(num_masks * size)},
    )
