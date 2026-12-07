"""Unit tests for reproducible dataset generation and serialization."""

from __future__ import annotations

from pathlib import Path

import numpy as np

from natureroute.dataset import (
    DEFAULT_SEED,
    generate_all_instances,
    load_instance,
)
from natureroute.tour import is_valid_tour

DATA_DIR = Path(__file__).resolve().parent.parent / "data"


def test_default_seed_is_4014() -> None:
    assert DEFAULT_SEED == 4014


def test_reproducible_generation() -> None:
    first = generate_all_instances(seed=4014)
    second = generate_all_instances(seed=4014)

    assert list(first.keys()) == ["instance_a", "instance_b", "instance_c", "instance_d"]
    for key in first:
        np.testing.assert_array_equal(first[key].coordinates, second[key].coordinates)
        np.testing.assert_array_equal(
            first[key].distance_matrix, second[key].distance_matrix
        )
        assert first[key].blocked_edges == second[key].blocked_edges


def test_instance_sizes_bounds_and_matrices() -> None:
    instances = generate_all_instances(seed=4014)
    expected_sizes = {
        "instance_a": 9,
        "instance_b": 28,
        "instance_c": 75,
        "instance_d": 28,
    }
    for name, expected_n in expected_sizes.items():
        graph = instances[name]
        assert graph.num_cities == expected_n
        assert graph.coordinates.shape == (expected_n, 2)
        assert graph.distance_matrix.shape == (expected_n, expected_n)
        assert np.all(graph.coordinates >= 0.0)
        assert np.all(graph.coordinates < 100.0)
        assert np.allclose(graph.distance_matrix, graph.distance_matrix.T, atol=1e-12)
        assert np.allclose(np.diag(graph.distance_matrix), 0.0, atol=1e-12)
        assert graph.metadata["seed"] == 4014


def test_instance_d_matches_b_with_three_blocked_edges() -> None:
    instances = generate_all_instances(seed=4014)
    inst_b = instances["instance_b"]
    inst_d = instances["instance_d"]

    assert len(inst_b.blocked_edges) == 0
    assert len(inst_d.blocked_edges) == 3
    np.testing.assert_array_equal(inst_b.coordinates, inst_d.coordinates)
    np.testing.assert_array_equal(inst_b.distance_matrix, inst_d.distance_matrix)

    canonical_tour = list(range(inst_d.num_cities)) + [0]
    assert is_valid_tour(canonical_tour, inst_d)


def test_saved_json_datasets_match_generated() -> None:
    instances = generate_all_instances(seed=4014)
    for name, expected_graph in instances.items():
        json_path = DATA_DIR / f"{name}.json"
        assert json_path.is_file(), f"Missing dataset file: {json_path}"
        loaded = load_instance(json_path)
        assert loaded.name == expected_graph.name
        assert loaded.num_cities == expected_graph.num_cities
        assert loaded.blocked_edges == expected_graph.blocked_edges
        np.testing.assert_allclose(
            loaded.coordinates, expected_graph.coordinates, rtol=1e-15, atol=1e-15
        )
        np.testing.assert_allclose(
            loaded.distance_matrix,
            expected_graph.distance_matrix,
            rtol=1e-15,
            atol=1e-15,
        )
        assert loaded.metadata["seed"] == 4014
