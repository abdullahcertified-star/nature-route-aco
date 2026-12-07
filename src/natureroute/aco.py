"""Ant Colony Optimization (Ant System) solver implemented from scratch."""

from __future__ import annotations

import math
import time
from dataclasses import dataclass, field
from typing import Any

import numpy as np

from natureroute.baselines import NoValidTourError
from natureroute.graph import TSPGraph
from natureroute.local_search import two_opt
from natureroute.tour import tour_length, validate_tour

_ZERO_DIST_ETA = 1e12
_MIN_PHEROMONE = 1e-15
_MIN_TOUR_LENGTH = 1e-12


@dataclass(frozen=True)
class ACOResult:
    """Result container for the Ant Colony Optimization (Ant System) solver.

    Attributes:
        tour: Best valid TSP tour found in ``[v0, v1, ..., v_{n-1}, v0]`` format.
        length: Total Euclidean length of ``tour`` in IEEE-754 ``float64``.
        best_so_far_history: Per-iteration best-so-far tour length (length ``num_iterations``).
        iteration_best_history: Per-iteration best ant tour length (length ``num_iterations``).
        iteration_feasible_counts: Number of feasible ant tours constructed in each iteration.
        runtime_seconds: Total wall-clock execution time in seconds.
        params: Dictionary of solver configuration parameters.
    """

    tour: list[int]
    length: float
    best_so_far_history: list[float]
    iteration_best_history: list[float]
    iteration_feasible_counts: list[int]
    runtime_seconds: float
    params: dict[str, Any] = field(default_factory=dict)


def _build_heuristic_matrix(graph: TSPGraph) -> tuple[np.ndarray, np.ndarray]:
    """Build the heuristic visibility matrix ``eta = 1 / d`` and unblocked mask."""
    n = graph.num_cities
    dist = graph.distance_matrix
    eta = np.zeros((n, n), dtype=np.float64)
    unblocked_mask = np.zeros((n, n), dtype=bool)

    for i in range(n):
        for j in range(i + 1, n):
            if graph.is_edge_blocked(i, j):
                continue
            d = float(dist[i, j])
            val = (1.0 / d) if d > 0.0 else _ZERO_DIST_ETA
            eta[i, j] = val
            eta[j, i] = val
            unblocked_mask[i, j] = True
            unblocked_mask[j, i] = True

    return eta, unblocked_mask


def _default_tau_0(graph: TSPGraph, unblocked_mask: np.ndarray) -> float:
    """Compute a positive initial pheromone intensity ``tau_0``."""
    n = graph.num_cities
    if n <= 1 or not np.any(unblocked_mask):
        return 1.0
    mean_dist = float(np.mean(graph.distance_matrix[unblocked_mask]))
    if mean_dist <= 0.0 or not math.isfinite(mean_dist):
        return 1.0
    return 1.0 / (n * mean_dist)


def _roulette_select(
    candidates: list[int],
    weights: list[float],
    rng: np.random.Generator,
) -> int:
    """Select a candidate city using roulette-wheel (fitness-proportionate) selection.

    Falls back to uniform random selection if total weight is zero or non-finite.
    """
    total = sum(weights)
    if total <= 0.0 or not math.isfinite(total):
        return candidates[int(rng.integers(0, len(candidates)))]

    threshold = float(rng.random()) * total
    cumulative = 0.0
    for city, w in zip(candidates, weights):
        cumulative += w
        if cumulative >= threshold:
            return city
    return candidates[-1]


def _edge_weight(tau_val: float, eta_val: float, alpha: float, beta: float) -> float:
    """Compute ``tau^alpha * eta^beta`` safely without raising OverflowError."""
    if tau_val <= 0.0 or eta_val <= 0.0:
        return 0.0
    try:
        tau_term = 1.0 if alpha == 0.0 else tau_val**alpha
        eta_term = 1.0 if beta == 0.0 else eta_val**beta
        return tau_term * eta_term
    except OverflowError:
        return math.inf


def _construct_ant_tour(
    graph: TSPGraph,
    tau: np.ndarray,
    eta: np.ndarray,
    alpha: float,
    beta: float,
    start_city: int,
    rng: np.random.Generator,
) -> list[int] | None:
    """Construct a single ant tour using the Ant System state transition rule."""
    n = graph.num_cities
    visited = [False] * n
    visited[start_city] = True
    tour = [start_city]
    current = start_city

    for _ in range(n - 1):
        candidates = [
            j
            for j in range(n)
            if not visited[j] and not graph.is_edge_blocked(current, j)
        ]
        if not candidates:
            return None

        weights = [
            _edge_weight(float(tau[current, j]), float(eta[current, j]), alpha, beta)
            for j in candidates
        ]
        next_city = _roulette_select(candidates, weights, rng)
        visited[next_city] = True
        tour.append(next_city)
        current = next_city

    if graph.is_edge_blocked(current, start_city):
        return None

    tour.append(start_city)
    return tour


def solve_aco(
    graph: TSPGraph,
    *,
    num_ants: int | None = None,
    num_iterations: int = 100,
    alpha: float = 1.0,
    beta: float = 2.0,
    rho: float = 0.5,
    q: float = 100.0,
    tau_0: float | None = None,
    use_2opt: bool = True,
    seed: int | None = None,
    start_city: int | None = None,
) -> ACOResult:
    """Solve a TSP instance using discrete Ant Colony Optimization (Ant System).

    Implements the Ant System state transition rule (roulette-wheel selection
    with ``tau^alpha * eta^beta``), global pheromone evaporation and deposit,
    safe handling of zero distances, zero probability totals, and blocked edges,
    and optional 2-opt local search refinement (``use_2opt``).

    Args:
        graph: Target ``TSPGraph`` instance.
        num_ants: Colony size ``m``. Defaults to ``graph.num_cities``.
        num_iterations: Number of ACO iterations ``T``.
        alpha: Pheromone trail exponent (``alpha >= 0``).
        beta: Heuristic visibility exponent (``beta >= 0``).
        rho: Pheromone evaporation rate in ``(0, 1]``.
        q: Pheromone deposit constant ``Q > 0``.
        tau_0: Initial pheromone level on unblocked edges. If ``None``,
            defaults to ``1 / (n * mean_unblocked_distance)``.
        use_2opt: Whether to apply blocked-edge-aware 2-opt local search to each
            feasible ant tour.
        seed: Explicit random seed for ``numpy.random.default_rng``.
        start_city: Optional fixed starting city for all ants. If ``None``,
            each ant starts at a seeded random city.

    Returns:
        ``ACOResult`` containing the best tour, length, and convergence history.

    Raises:
        ValueError: If any hyperparameter is out of its valid domain.
        NoValidTourError: If no ant constructs a valid tour across all iterations.
    """
    n = graph.num_cities
    m = n if num_ants is None else num_ants

    if m < 1:
        raise ValueError(f"num_ants must be >= 1, got {m}.")
    if num_iterations < 1:
        raise ValueError(f"num_iterations must be >= 1, got {num_iterations}.")
    if alpha < 0.0:
        raise ValueError(f"alpha must be >= 0.0, got {alpha}.")
    if beta < 0.0:
        raise ValueError(f"beta must be >= 0.0, got {beta}.")
    if not (0.0 < rho <= 1.0):
        raise ValueError(f"rho must be in (0, 1], got {rho}.")
    if q <= 0.0:
        raise ValueError(f"q must be > 0.0, got {q}.")
    if tau_0 is not None and tau_0 <= 0.0:
        raise ValueError(f"tau_0 must be > 0.0, got {tau_0}.")
    if start_city is not None and not (0 <= start_city < n):
        raise ValueError(f"start_city must be in [0, {n}), got {start_city}.")

    t0 = time.perf_counter()
    rng = np.random.default_rng(seed)

    eta, unblocked_mask = _build_heuristic_matrix(graph)
    init_tau = _default_tau_0(graph, unblocked_mask) if tau_0 is None else float(tau_0)

    params: dict[str, Any] = {
        "num_ants": m,
        "num_iterations": num_iterations,
        "alpha": alpha,
        "beta": beta,
        "rho": rho,
        "q": q,
        "tau_0": init_tau,
        "use_2opt": use_2opt,
        "seed": seed,
        "start_city": start_city,
    }

    if n == 1:
        origin = 0 if start_city is None else start_city
        tour = [origin, origin]
        validate_tour(tour, graph)
        return ACOResult(
            tour=tour,
            length=0.0,
            best_so_far_history=[0.0] * num_iterations,
            iteration_best_history=[0.0] * num_iterations,
            iteration_feasible_counts=[m] * num_iterations,
            runtime_seconds=time.perf_counter() - t0,
            params=params,
        )

    tau = np.zeros((n, n), dtype=np.float64)
    tau[unblocked_mask] = init_tau

    best_tour: list[int] | None = None
    best_length = math.inf
    best_so_far_history: list[float] = []
    iteration_best_history: list[float] = []
    iteration_feasible_counts: list[int] = []

    for _ in range(num_iterations):
        ant_solutions: list[tuple[list[int], float]] = []
        iter_best_length = math.inf

        for _ant in range(m):
            origin = start_city if start_city is not None else int(rng.integers(0, n))
            tour = _construct_ant_tour(
                graph=graph,
                tau=tau,
                eta=eta,
                alpha=alpha,
                beta=beta,
                start_city=origin,
                rng=rng,
            )
            if tour is None:
                continue

            if use_2opt:
                refined = two_opt(tour, graph)
                tour = refined.tour
                length = refined.length
            else:
                length = tour_length(tour, graph, validate=False)

            ant_solutions.append((tour, length))
            if length < iter_best_length:
                iter_best_length = length
            if length < best_length:
                best_length = length
                best_tour = list(tour)

        # Global pheromone evaporation on unblocked off-diagonal edges.
        tau[unblocked_mask] *= 1.0 - rho

        # Global pheromone deposit from all feasible ant tours in this iteration.
        for tour, length in ant_solutions:
            deposit = q / max(length, _MIN_TOUR_LENGTH)
            for idx in range(n):
                u, v = tour[idx], tour[idx + 1]
                tau[u, v] += deposit
                tau[v, u] += deposit

        # Prevent total pheromone underflow while keeping blocked edges at 0.0.
        tau[unblocked_mask] = np.maximum(tau[unblocked_mask], _MIN_PHEROMONE)

        iteration_feasible_counts.append(len(ant_solutions))
        iteration_best_history.append(iter_best_length)
        best_so_far_history.append(best_length)

    if best_tour is None:
        raise NoValidTourError(
            f"ACO failed to construct any valid tour across {num_iterations} "
            f"iterations on graph '{graph.name}'."
        )

    validate_tour(best_tour, graph)
    final_length = tour_length(best_tour, graph, validate=False)
    elapsed = time.perf_counter() - t0

    return ACOResult(
        tour=best_tour,
        length=final_length,
        best_so_far_history=best_so_far_history,
        iteration_best_history=iteration_best_history,
        iteration_feasible_counts=iteration_feasible_counts,
        runtime_seconds=elapsed,
        params=params,
    )
