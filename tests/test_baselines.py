"""Unit and integration tests for PHASE_03 baseline TSP solvers."""

from __future__ import annotations

import math
from pathlib import Path

import numpy as np
import pytest

from natureroute.baselines import (
    MAX_BRUTE_FORCE_CITIES,
    MAX_HELD_KARP_CITIES,
    NoValidTourError,
    solve_brute_force,
    solve_held_karp,
    solve_nearest_neighbour,
    solve_nearest_neighbour_multistart,
)
from natureroute.dataset import generate_instance, load_instance
from natureroute.graph import TSPGraph, build_euclidean_distance_matrix
from natureroute.tour import is_valid_tour, tour_length, validate_tour

DATA_DIR = Path(__file__).resolve().parent.parent / "data"


def _make_dummy_graph(n: int, blocked: frozenset[tuple[int, int]] = frozenset()) -> TSPGraph:
    coords = np.column_stack(
        [np.arange(n, dtype=np.float64), np.zeros(n, dtype=np.float64)]
    )
    dist = build_euclidean_distance_matrix(coords)
    return TSPGraph(
        name=f"dummy_{n}",
        coordinates=coords,
        distance_matrix=dist,
        blocked_edges=blocked,
    )


def test_brute_force_enforces_n_le_12_guard() -> None:
    graph_13 = _make_dummy_graph(MAX_BRUTE_FORCE_CITIES + 1)
    with pytest.raises(ValueError, match="n <= 12"):
        solve_brute_force(graph_13)


def test_held_karp_enforces_n_le_20_guard() -> None:
    graph_21 = _make_dummy_graph(MAX_HELD_KARP_CITIES + 1)
    with pytest.raises(ValueError, match="n <= 20"):
        solve_held_karp(graph_21)

    instance_b = load_instance(DATA_DIR / "instance_b.json")
    with pytest.raises(ValueError, match="n <= 20"):
        solve_held_karp(instance_b)


@pytest.mark.parametrize("n,seed", [(5, 101), (5, 202), (6, 303), (6, 404)])
def test_brute_force_matches_held_karp_on_synthetic_graphs(n: int, seed: int) -> None:
    graph = generate_instance(name=f"synth_{n}_{seed}", num_cities=n, seed=seed)
    bf = solve_brute_force(graph)
    hk = solve_held_karp(graph)

    validate_tour(bf.tour, graph)
    validate_tour(hk.tour, graph)
    assert bf.tour[0] == 0 and bf.tour[-1] == 0
    assert hk.tour[0] == 0 and hk.tour[-1] == 0
    assert math.isclose(bf.length, hk.length, rel_tol=1e-12, abs_tol=1e-12)
    assert math.isclose(bf.length, tour_length(bf.tour, graph), rel_tol=1e-12, abs_tol=1e-12)
    assert math.isclose(hk.length, tour_length(hk.tour, graph), rel_tol=1e-12, abs_tol=1e-12)


def test_brute_force_matches_held_karp_on_synthetic_blocked_graph() -> None:
    base = generate_instance(name="synth_6_blocked", num_cities=6, seed=777)
    blocked = frozenset({(0, 1), (2, 4), (3, 5)})
    graph = TSPGraph(
        name=base.name,
        coordinates=base.coordinates,
        distance_matrix=base.distance_matrix,
        blocked_edges=blocked,
    )
    bf = solve_brute_force(graph)
    hk = solve_held_karp(graph)

    validate_tour(bf.tour, graph)
    validate_tour(hk.tour, graph)
    assert math.isclose(bf.length, hk.length, rel_tol=1e-12, abs_tol=1e-12)


def test_brute_force_matches_held_karp_on_instance_a() -> None:
    instance_a = load_instance(DATA_DIR / "instance_a.json")
    bf = solve_brute_force(instance_a)
    hk = solve_held_karp(instance_a)

    validate_tour(bf.tour, instance_a)
    validate_tour(hk.tour, instance_a)
    assert math.isclose(bf.length, hk.length, rel_tol=1e-12, abs_tol=1e-12)

    nn = solve_nearest_neighbour(instance_a, start_city=0)
    validate_tour(nn.tour, instance_a)
    assert nn.length >= hk.length - 1e-12


def test_trivial_one_and_two_city_graphs() -> None:
    g1 = _make_dummy_graph(1)
    for solver in (solve_brute_force, solve_held_karp, solve_nearest_neighbour):
        res = solver(g1)
        assert res.tour == [0, 0]
        assert res.length == 0.0

    g2 = _make_dummy_graph(2)
    for solver in (solve_brute_force, solve_held_karp, solve_nearest_neighbour):
        res = solver(g2)
        assert res.tour == [0, 1, 0]
        assert math.isclose(res.length, 2.0, rel_tol=1e-12, abs_tol=1e-12)


def test_infeasible_graph_raises_no_valid_tour() -> None:
    # Block all edges incident to city 0 on a 4-city graph.
    g = _make_dummy_graph(4, blocked=frozenset({(0, 1), (0, 2), (0, 3)}))
    with pytest.raises(NoValidTourError):
        solve_brute_force(g)
    with pytest.raises(NoValidTourError):
        solve_held_karp(g)
    with pytest.raises(NoValidTourError):
        solve_nearest_neighbour(g, start_city=0)


def test_nearest_neighbour_respects_blocked_edges_and_return_edge() -> None:
    # 4 cities on unit square: 0=(0,0), 1=(1,0), 2=(1,1), 3=(0,1)
    coords = np.array([[0.0, 0.0], [1.0, 0.0], [1.0, 1.0], [0.0, 1.0]])
    dist = build_euclidean_distance_matrix(coords)

    # Block (0, 1): from 0, nearest unblocked is 3 (dist 1.0), then 2 (1.0), then 1 (1.0), return (1, 0) (1.0).
    g_avoid = TSPGraph(
        name="square_avoid",
        coordinates=coords,
        distance_matrix=dist,
        blocked_edges=frozenset({(0, 1)}),
    )
    # Wait: (1, 0) is also blocked since edges are undirected, so return from 1 -> 0 is blocked!
    with pytest.raises(NoValidTourError, match="return edge"):
        solve_nearest_neighbour(g_avoid, start_city=0)

    # Block only diagonal (1, 3): from 0 -> 1 -> 2 -> 3 -> 0 should succeed cleanly.
    g_diag = TSPGraph(
        name="square_diag_blocked",
        coordinates=coords,
        distance_matrix=dist,
        blocked_edges=frozenset({(1, 3)}),
    )
    res = solve_nearest_neighbour(g_diag, start_city=0)
    assert is_valid_tour(res.tour, g_diag)
    assert math.isclose(res.length, 4.0, rel_tol=1e-12, abs_tol=1e-12)


def test_nearest_neighbour_on_all_benchmark_instances() -> None:
    for name in ("instance_a", "instance_b", "instance_c", "instance_d"):
        graph = load_instance(DATA_DIR / f"{name}.json")
        res = solve_nearest_neighbour(graph, start_city=0)
        validate_tour(res.tour, graph)
        assert math.isclose(res.length, tour_length(res.tour, graph), rel_tol=1e-12, abs_tol=1e-12)

        ms = solve_nearest_neighbour_multistart(graph)
        validate_tour(ms.tour, graph)
        assert ms.length <= res.length + 1e-12


def test_nearest_neighbour_invalid_start_city() -> None:
    g = _make_dummy_graph(4)
    with pytest.raises(ValueError, match="start_city"):
        solve_nearest_neighbour(g, start_city=-1)
    with pytest.raises(ValueError, match="start_city"):
        solve_nearest_neighbour(g, start_city=4)
