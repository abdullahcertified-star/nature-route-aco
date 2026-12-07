"""Tour representation, strict validation, and length calculation."""

from __future__ import annotations

from typing import Sequence

from natureroute.graph import TSPGraph


class TourValidationError(ValueError):
    """Raised when a tour violates structural or graph-feasibility constraints."""


def validate_tour(tour: Sequence[int], graph: TSPGraph) -> None:
    """Strictly validate a TSP tour against ``graph``.

    Expected tour format is ``[v0, v1, ..., v_{n-1}, v0]`` of length ``n + 1``.

    Raises:
        TourValidationError: If the tour has wrong length, non-integer elements,
            out-of-range city indices, mismatched start/end city, missing or
            duplicate cities, or traverses any blocked edge.
    """
    n = graph.num_cities
    if isinstance(tour, (str, bytes)):
        raise TourValidationError("Tour must be a sequence of integer city indices.")

    try:
        tour_list = list(tour)
    except TypeError as exc:
        raise TourValidationError("Tour must be an iterable sequence.") from exc

    if len(tour_list) != n + 1:
        raise TourValidationError(
            f"Invalid tour length {len(tour_list)}; expected {n + 1} for {n} cities."
        )

    for idx, city in enumerate(tour_list):
        if isinstance(city, bool) or not isinstance(city, int):
            raise TourValidationError(
                f"Tour element at position {idx} must be int, got {type(city).__name__}."
            )
        if not (0 <= city < n):
            raise TourValidationError(
                f"City index {city} at position {idx} is out of range [0, {n})."
            )

    if tour_list[0] != tour_list[-1]:
        raise TourValidationError(
            f"Tour must start and end at the same city; got start={tour_list[0]}, end={tour_list[-1]}."
        )

    visited = tour_list[:-1]
    seen: set[int] = set()
    duplicates: list[int] = []
    for city in visited:
        if city in seen:
            duplicates.append(city)
        seen.add(city)

    if duplicates:
        raise TourValidationError(
            f"Tour contains duplicate cities: {sorted(set(duplicates))}."
        )

    missing = sorted(set(range(n)) - seen)
    if missing:
        raise TourValidationError(f"Tour is missing cities: {missing}.")

    for step in range(n):
        u, v = tour_list[step], tour_list[step + 1]
        if graph.is_edge_blocked(u, v):
            raise TourValidationError(
                f"Tour traverses blocked edge ({u}, {v}) at step {step}."
            )


def is_valid_tour(tour: Sequence[int], graph: TSPGraph) -> bool:
    """Return True if ``tour`` is valid for ``graph``, otherwise False."""
    try:
        validate_tour(tour, graph)
    except TourValidationError:
        return False
    return True


def tour_length(tour: Sequence[int], graph: TSPGraph, *, validate: bool = True) -> float:
    """Compute the total Euclidean length of ``tour`` on ``graph``.

    Args:
        tour: Tour in ``[v0, v1, ..., v_{n-1}, v0]`` format.
        graph: Target ``TSPGraph`` instance.
        validate: If True (default), validate the tour before summing edge weights.

    Returns:
        Total tour length as IEEE-754 ``float``.
    """
    if validate:
        validate_tour(tour, graph)

    total = 0.0
    for i in range(len(tour) - 1):
        total += float(graph.distance_matrix[tour[i], tour[i + 1]])
    return total
