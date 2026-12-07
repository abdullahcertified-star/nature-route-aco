"""Unit tests for TSPGraph, tour validation, and tour length computation."""

from __future__ import annotations

import math

import numpy as np
import pytest

from natureroute.dataset import generate_all_instances
from natureroute.graph import TSPGraph, build_euclidean_distance_matrix
from natureroute.tour import (
    TourValidationError,
    is_valid_tour,
    tour_length,
    validate_tour,
)


def _square_graph(blocked: frozenset[tuple[int, int]] = frozenset()) -> TSPGraph:
    coords = np.array([[0.0, 0.0], [1.0, 0.0], [1.0, 1.0], [0.0, 1.0]])
    dist = build_euclidean_distance_matrix(coords)
    return TSPGraph(
        name="unit_square",
        coordinates=coords,
        distance_matrix=dist,
        blocked_edges=blocked,
    )


def test_valid_tour_and_length_on_unit_square() -> None:
    graph = _square_graph()
    tour = [0, 1, 2, 3, 0]
    validate_tour(tour, graph)
    assert is_valid_tour(tour, graph)
    assert math.isclose(tour_length(tour, graph), 4.0, rel_tol=1e-12, abs_tol=1e-12)

    rotated = [2, 3, 0, 1, 2]
    assert is_valid_tour(rotated, graph)
    assert math.isclose(tour_length(rotated, graph), 4.0, rel_tol=1e-12, abs_tol=1e-12)


def test_rejects_wrong_length() -> None:
    graph = _square_graph()
    for bad_tour in [[], [0, 1, 2, 0], [0, 1, 2, 3, 0, 1]]:
        assert not is_valid_tour(bad_tour, graph)
        with pytest.raises(TourValidationError):
            validate_tour(bad_tour, graph)


def test_rejects_non_integer_and_out_of_range() -> None:
    graph = _square_graph()
    for bad_tour in [
        [0, 1, 2, True, 0],
        [0, 1.0, 2, 3, 0],
        [0, 1, 2, 4, 0],
        [-1, 1, 2, 3, -1],
    ]:
        with pytest.raises(TourValidationError):
            validate_tour(bad_tour, graph)  # type: ignore[arg-type]


def test_rejects_wrong_start_end() -> None:
    graph = _square_graph()
    with pytest.raises(TourValidationError, match="start and end"):
        validate_tour([0, 1, 2, 3, 1], graph)


def test_rejects_duplicate_and_missing_cities() -> None:
    graph = _square_graph()
    with pytest.raises(TourValidationError, match="duplicate"):
        validate_tour([0, 1, 1, 3, 0], graph)


def test_rejects_blocked_edges_symmetrically() -> None:
    graph = _square_graph(blocked=frozenset({(1, 2)}))
    assert not is_valid_tour([0, 1, 2, 3, 0], graph)
    assert not is_valid_tour([0, 3, 2, 1, 0], graph)
    with pytest.raises(TourValidationError, match="blocked edge"):
        validate_tour([0, 3, 2, 1, 0], graph)

    # Diagonal tour avoiding (1, 2) should still be valid: 0 -> 2 -> 3 -> 1 -> 0
    valid_alt = [0, 2, 3, 1, 0]
    assert is_valid_tour(valid_alt, graph)
    expected = math.sqrt(2.0) + 1.0 + math.sqrt(2.0) + 1.0
    assert math.isclose(
        tour_length(valid_alt, graph), expected, rel_tol=1e-12, abs_tol=1e-12
    )


def test_instance_d_rejects_tour_using_blocked_edge() -> None:
    inst_d = generate_all_instances(seed=4014)["instance_d"]
    u, v = next(iter(sorted(inst_d.blocked_edges)))
    remaining = [c for c in range(inst_d.num_cities) if c not in (u, v)]
    invalid_tour = [u, v, *remaining, u]
    assert not is_valid_tour(invalid_tour, inst_d)
    with pytest.raises(TourValidationError, match="blocked edge"):
        tour_length(invalid_tour, inst_d)
