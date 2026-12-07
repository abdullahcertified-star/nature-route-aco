"""Unit and integration tests for PHASE_04 ACO solver and 2-opt local search."""

from __future__ import annotations

import math
from pathlib import Path

import numpy as np
import pytest

from natureroute.aco import ACOResult, _roulette_select, solve_aco
from natureroute.baselines import NoValidTourError, solve_held_karp, solve_nearest_neighbour
from natureroute.dataset import load_instance
from natureroute.graph import TSPGraph, build_euclidean_distance_matrix
from natureroute.local_search import TwoOptResult, two_opt
from natureroute.tour import TourValidationError, is_valid_tour, tour_length, validate_tour

DATA_DIR = Path(__file__).resolve().parent.parent / "data"


def _make_square_graph(blocked: frozenset[tuple[int, int]] = frozenset()) -> TSPGraph:
    coords = np.array(
        [[0.0, 0.0], [1.0, 0.0], [1.0, 1.0], [0.0, 1.0]],
        dtype=np.float64,
    )
    dist = build_euclidean_distance_matrix(coords)
    return TSPGraph(
        name="unit_square",
        coordinates=coords,
        distance_matrix=dist,
        blocked_edges=blocked,
    )


def test_two_opt_uncrosses_square_tour() -> None:
    graph = _make_square_graph()
    # Crossing tour: (0,0) -> (1,1) -> (1,0) -> (0,1) -> (0,0)
    # Length = sqrt(2) + 1 + sqrt(2) + 1 = 2 + 2*sqrt(2) ~= 4.8284
    crossing_tour = [0, 2, 1, 3, 0]
    res = two_opt(crossing_tour, graph)
    assert isinstance(res, TwoOptResult)
    validate_tour(res.tour, graph)
    assert res.swaps >= 1
    assert res.passes >= 1
    assert math.isclose(res.length, 4.0, rel_tol=1e-12, abs_tol=1e-12)


def test_two_opt_respects_blocked_edges() -> None:
    # Block (0, 1) and (2, 3) so the uncrossed perimeter [0, 1, 2, 3, 0] is forbidden.
    # Crossing tour [0, 2, 1, 3, 0] uses edges (0,2), (2,1), (1,3), (3,0) - all unblocked!
    # The only 2-opt swap (i=1, j=2) would introduce (0,1) and (2,3), which are blocked.
    graph = _make_square_graph(blocked=frozenset({(0, 1), (2, 3)}))
    crossing_tour = [0, 2, 1, 3, 0]
    res = two_opt(crossing_tour, graph)
    validate_tour(res.tour, graph)
    assert res.swaps == 0
    assert res.tour == crossing_tour
    assert math.isclose(res.length, tour_length(crossing_tour, graph), rel_tol=1e-12)


def test_two_opt_improves_nearest_neighbour_on_instance_d() -> None:
    instance_d = load_instance(DATA_DIR / "instance_d.json")
    nn = solve_nearest_neighbour(instance_d, start_city=0)
    res = two_opt(nn.tour, instance_d)
    validate_tour(res.tour, instance_d)
    assert res.length <= nn.length + 1e-12


def test_two_opt_small_and_invalid_inputs() -> None:
    coords3 = np.array([[0.0, 0.0], [1.0, 0.0], [0.0, 1.0]], dtype=np.float64)
    g3 = TSPGraph(
        name="tri",
        coordinates=coords3,
        distance_matrix=build_euclidean_distance_matrix(coords3),
    )
    res3 = two_opt([0, 1, 2, 0], g3)
    assert res3.tour == [0, 1, 2, 0]
    assert res3.swaps == 0

    with pytest.raises(TourValidationError):
        two_opt([0, 1, 0], g3)
    with pytest.raises(ValueError, match="max_passes"):
        two_opt([0, 1, 2, 0], g3, max_passes=0)
    with pytest.raises(ValueError, match="tol"):
        two_opt([0, 1, 2, 0], g3, tol=-1e-3)


@pytest.mark.parametrize("use_2opt", [False, True])
def test_aco_seed_reproducibility(use_2opt: bool) -> None:
    instance_a = load_instance(DATA_DIR / "instance_a.json")
    r1 = solve_aco(
        instance_a,
        num_ants=12,
        num_iterations=25,
        use_2opt=use_2opt,
        seed=42,
    )
    r2 = solve_aco(
        instance_a,
        num_ants=12,
        num_iterations=25,
        use_2opt=use_2opt,
        seed=42,
    )
    assert isinstance(r1, ACOResult)
    assert r1.tour == r2.tour
    assert r1.length == r2.length
    assert r1.best_so_far_history == r2.best_so_far_history
    assert r1.iteration_best_history == r2.iteration_best_history
    assert r1.iteration_feasible_counts == r2.iteration_feasible_counts


def test_aco_convergence_history_invariants() -> None:
    instance_a = load_instance(DATA_DIR / "instance_a.json")
    res = solve_aco(
        instance_a,
        num_ants=10,
        num_iterations=30,
        use_2opt=False,
        seed=123,
    )
    validate_tour(res.tour, instance_a)
    assert len(res.best_so_far_history) == 30
    assert len(res.iteration_best_history) == 30
    assert len(res.iteration_feasible_counts) == 30

    for t in range(30):
        assert res.best_so_far_history[t] <= res.iteration_best_history[t] + 1e-12
        if t > 0:
            assert res.best_so_far_history[t] <= res.best_so_far_history[t - 1] + 1e-12

    assert math.isclose(res.best_so_far_history[-1], res.length, rel_tol=1e-12, abs_tol=1e-12)
    assert math.isclose(res.length, tour_length(res.tour, instance_a), rel_tol=1e-12)


def test_aco_handles_zero_distances_safely() -> None:
    # Cities 0 and 1 are coincident (distance == 0.0).
    coords = np.array(
        [[0.0, 0.0], [0.0, 0.0], [3.0, 0.0], [3.0, 4.0], [0.0, 4.0]],
        dtype=np.float64,
    )
    graph = TSPGraph(
        name="coincident_cities",
        coordinates=coords,
        distance_matrix=build_euclidean_distance_matrix(coords),
    )
    res = solve_aco(graph, num_ants=8, num_iterations=15, use_2opt=True, seed=7)
    validate_tour(res.tour, graph)
    assert math.isfinite(res.length)
    assert all(math.isfinite(x) for x in res.best_so_far_history)


def test_aco_handles_zero_probability_total_via_uniform_fallback() -> None:
    rng = np.random.default_rng(99)
    chosen = _roulette_select([0, 1, 2, 3], [0.0, 0.0, 0.0, 0.0], rng)
    assert chosen in {0, 1, 2, 3}

    # Large alpha and beta with tiny tau_0 also exercise safe overflow/underflow fallback.
    graph = _make_square_graph()
    res = solve_aco(
        graph,
        num_ants=6,
        num_iterations=10,
        alpha=1000.0,
        beta=1000.0,
        tau_0=1e-5,
        use_2opt=False,
        seed=99,
    )
    validate_tour(res.tour, graph)
    assert math.isfinite(res.length)


def test_aco_respects_blocked_edges_on_instance_d() -> None:
    instance_d = load_instance(DATA_DIR / "instance_d.json")
    res = solve_aco(
        instance_d,
        num_ants=20,
        num_iterations=30,
        use_2opt=True,
        seed=4014,
    )
    assert is_valid_tour(res.tour, instance_d)
    for i in range(len(res.tour) - 1):
        assert not instance_d.is_edge_blocked(res.tour[i], res.tour[i + 1])


def test_aco_raises_no_valid_tour_on_impossible_graph() -> None:
    # City 0 is completely isolated (all incident edges blocked).
    graph = _make_square_graph(blocked=frozenset({(0, 1), (0, 2), (0, 3)}))
    with pytest.raises(NoValidTourError):
        solve_aco(graph, num_ants=5, num_iterations=5, use_2opt=True, seed=1)


def test_aco_matches_held_karp_optimum_on_instance_a() -> None:
    instance_a = load_instance(DATA_DIR / "instance_a.json")
    hk = solve_held_karp(instance_a)
    aco = solve_aco(
        instance_a,
        num_ants=15,
        num_iterations=40,
        use_2opt=True,
        seed=4014,
    )
    validate_tour(aco.tour, instance_a)
    assert math.isclose(aco.length, hk.length, rel_tol=1e-9, abs_tol=1e-9)


def test_aco_single_city_and_parameter_validation() -> None:
    coords1 = np.array([[2.5, -1.0]], dtype=np.float64)
    g1 = TSPGraph(
        name="single",
        coordinates=coords1,
        distance_matrix=build_euclidean_distance_matrix(coords1),
    )
    res1 = solve_aco(g1, num_ants=3, num_iterations=4, seed=1)
    assert res1.tour == [0, 0]
    assert res1.length == 0.0
    assert res1.best_so_far_history == [0.0, 0.0, 0.0, 0.0]

    g4 = _make_square_graph()
    with pytest.raises(ValueError, match="num_ants"):
        solve_aco(g4, num_ants=0)
    with pytest.raises(ValueError, match="num_iterations"):
        solve_aco(g4, num_iterations=0)
    with pytest.raises(ValueError, match="alpha"):
        solve_aco(g4, alpha=-0.1)
    with pytest.raises(ValueError, match="beta"):
        solve_aco(g4, beta=-0.1)
    with pytest.raises(ValueError, match="rho"):
        solve_aco(g4, rho=0.0)
    with pytest.raises(ValueError, match="rho"):
        solve_aco(g4, rho=1.5)
    with pytest.raises(ValueError, match="q"):
        solve_aco(g4, q=0.0)
    with pytest.raises(ValueError, match="tau_0"):
        solve_aco(g4, tau_0=0.0)
    with pytest.raises(ValueError, match="start_city"):
        solve_aco(g4, start_city=4)
