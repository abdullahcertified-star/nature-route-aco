"""Greedy Nearest Neighbour TSP heuristic respecting blocked edges."""

from __future__ import annotations

import math
import time

from natureroute.baselines import BaselineResult, NoValidTourError
from natureroute.graph import TSPGraph
from natureroute.tour import tour_length, validate_tour


def solve_nearest_neighbour(
    graph: TSPGraph, start_city: int = 0
) -> BaselineResult:
    """Construct a TSP tour greedily by always visiting the nearest unvisited city.

    Respects blocked edges at every step as well as on the final return edge
    back to ``start_city``. Ties in Euclidean distance are broken
    deterministically by choosing the smallest city index.

    Args:
        graph: Target ``TSPGraph`` instance.
        start_city: Index of the starting (and ending) city in ``[0, n)``.

    Returns:
        ``BaselineResult`` containing the constructed tour, length, and runtime.

    Raises:
        ValueError: If ``start_city`` is out of range ``[0, n)``.
        NoValidTourError: If the greedy walk reaches a dead end or the return
            edge to ``start_city`` is blocked.
    """
    n = graph.num_cities
    if not (0 <= start_city < n):
        raise ValueError(
            f"start_city must be in [0, {n}), got {start_city}."
        )

    t0 = time.perf_counter()

    if n == 1:
        tour = [start_city, start_city]
        validate_tour(tour, graph)
        elapsed = time.perf_counter() - t0
        return BaselineResult(
            algorithm="nearest_neighbour",
            tour=tour,
            length=tour_length(tour, graph, validate=False),
            runtime_seconds=elapsed,
            metadata={"start_city": start_city},
        )

    dist = graph.distance_matrix
    visited = [False] * n
    visited[start_city] = True
    tour: list[int] = [start_city]
    current = start_city

    for _ in range(n - 1):
        best_next = -1
        best_dist = math.inf
        for candidate in range(n):
            if visited[candidate]:
                continue
            if graph.is_edge_blocked(current, candidate):
                continue
            d = float(dist[current, candidate])
            if d < best_dist:
                best_dist = d
                best_next = candidate

        if best_next == -1:
            raise NoValidTourError(
                f"Nearest Neighbour got stuck at city {current} "
                f"(visited {len(tour)}/{n} cities) on graph '{graph.name}'."
            )

        visited[best_next] = True
        tour.append(best_next)
        current = best_next

    if graph.is_edge_blocked(current, start_city):
        raise NoValidTourError(
            f"Nearest Neighbour return edge ({current}, {start_city}) is blocked "
            f"on graph '{graph.name}'."
        )

    tour.append(start_city)
    validate_tour(tour, graph)
    length = tour_length(tour, graph, validate=False)
    elapsed = time.perf_counter() - t0

    return BaselineResult(
        algorithm="nearest_neighbour",
        tour=tour,
        length=length,
        runtime_seconds=elapsed,
        metadata={"start_city": start_city},
    )


def solve_nearest_neighbour_multistart(graph: TSPGraph) -> BaselineResult:
    """Run Nearest Neighbour from every city and return the shortest valid tour.

    Args:
        graph: Target ``TSPGraph`` instance.

    Returns:
        ``BaselineResult`` for the best feasible tour across all start cities.

    Raises:
        NoValidTourError: If no starting city yields a valid Hamiltonian tour.
    """
    t0 = time.perf_counter()
    best_result: BaselineResult | None = None
    feasible_starts = 0

    for start_city in range(graph.num_cities):
        try:
            res = solve_nearest_neighbour(graph, start_city=start_city)
        except NoValidTourError:
            continue
        feasible_starts += 1
        if best_result is None or res.length < best_result.length:
            best_result = res

    if best_result is None:
        raise NoValidTourError(
            f"Nearest Neighbour failed from all {graph.num_cities} start cities "
            f"on graph '{graph.name}'."
        )

    elapsed = time.perf_counter() - t0
    return BaselineResult(
        algorithm="nearest_neighbour_multistart",
        tour=best_result.tour,
        length=best_result.length,
        runtime_seconds=elapsed,
        metadata={
            "best_start_city": best_result.metadata["start_city"],
            "feasible_starts": feasible_starts,
            "total_starts": graph.num_cities,
        },
    )
