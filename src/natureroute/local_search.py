"""2-opt local search improvement heuristic respecting blocked edges."""

from __future__ import annotations

import time
from dataclasses import dataclass
from typing import Sequence

from natureroute.graph import TSPGraph
from natureroute.tour import tour_length, validate_tour


@dataclass(frozen=True)
class TwoOptResult:
    """Result container for 2-opt local search.

    Attributes:
        tour: Improved (or unchanged) valid TSP tour in ``[v0, ..., v_{n-1}, v0]`` format.
        length: Total Euclidean tour length in IEEE-754 ``float64``.
        swaps: Number of improving 2-opt edge-swap moves applied.
        passes: Number of full neighborhood scan passes performed.
        runtime_seconds: Wall-clock execution time in seconds.
    """

    tour: list[int]
    length: float
    swaps: int
    passes: int
    runtime_seconds: float


def two_opt(
    tour: Sequence[int],
    graph: TSPGraph,
    *,
    max_passes: int | None = None,
    tol: float = 1e-12,
) -> TwoOptResult:
    """Improve a valid TSP tour using first-improvement 2-opt local search.

    For each candidate segment ``tour[i : j + 1]`` with ``1 <= i < j <= n - 1``
    (excluding the trivial full-tour reversal ``i == 1 and j == n - 1``),
    replaces edges ``(tour[i - 1], tour[i])`` and ``(tour[j], tour[j + 1])``
    with ``(tour[i - 1], tour[j])`` and ``(tour[i], tour[j + 1])`` if and only
    if neither new edge is blocked and the move strictly reduces tour length
    by more than ``tol``.

    Args:
        tour: Input tour in ``[v0, v1, ..., v_{n-1}, v0]`` format.
        graph: Target ``TSPGraph`` instance.
        max_passes: Optional upper bound on the number of full scan passes.
            If ``None``, iterates until a local optimum is reached.
        tol: Minimum strict improvement threshold to accept a swap.

    Returns:
        ``TwoOptResult`` with the resulting valid tour and diagnostics.

    Raises:
        TourValidationError: If the input ``tour`` is invalid for ``graph``.
        ValueError: If ``max_passes`` is non-positive or ``tol < 0``.
    """
    if max_passes is not None and max_passes < 1:
        raise ValueError(f"max_passes must be >= 1, got {max_passes}.")
    if tol < 0.0:
        raise ValueError(f"tol must be >= 0.0, got {tol}.")

    validate_tour(tour, graph)
    t0 = time.perf_counter()

    current = list(tour)
    n = graph.num_cities

    if n <= 3:
        length = tour_length(current, graph, validate=False)
        return TwoOptResult(
            tour=current,
            length=length,
            swaps=0,
            passes=0,
            runtime_seconds=time.perf_counter() - t0,
        )

    dist = graph.distance_matrix
    blocked = graph.blocked_edges
    swaps = 0
    passes = 0

    while max_passes is None or passes < max_passes:
        passes += 1
        improved = False

        for i in range(1, n - 1):
            a = current[i - 1]
            b = current[i]
            d_ab = float(dist[a, b])

            # j == n - 1 when i == 1 only reverses the entire cycle.
            j_end = n - 1 if i == 1 else n
            for j in range(i + 1, j_end):
                c = current[j]
                d = current[j + 1]

                # Skip moves that introduce any blocked edge.
                edge1 = (a, c) if a <= c else (c, a)
                if edge1 in blocked:
                    continue
                edge2 = (b, d) if b <= d else (d, b)
                if edge2 in blocked:
                    continue

                delta = (float(dist[a, c]) + float(dist[b, d])) - (d_ab + float(dist[c, d]))
                if delta < -tol:
                    current[i : j + 1] = reversed(current[i : j + 1])
                    swaps += 1
                    improved = True
                    # Update b and d_ab because current[i] changed after reversal.
                    b = current[i]
                    d_ab = float(dist[a, b])

        if not improved:
            break

    validate_tour(current, graph)
    length = tour_length(current, graph, validate=False)
    elapsed = time.perf_counter() - t0

    return TwoOptResult(
        tour=current,
        length=length,
        swaps=swaps,
        passes=passes,
        runtime_seconds=elapsed,
    )
