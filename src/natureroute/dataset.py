"""Reproducible benchmark dataset generation and serialization (Instances A-D)."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Sequence

import numpy as np

from natureroute.graph import (
    TSPGraph,
    build_euclidean_distance_matrix,
    canonical_edge,
)
from natureroute.tour import is_valid_tour

DEFAULT_SEED = 4014
GRID_MIN = 0.0
GRID_MAX = 100.0
FLOAT_POLICY = "IEEE-754 float64; np.hypot Euclidean distance; symmetric matrix; no intermediate rounding"

INSTANCE_SPECS: dict[str, dict[str, object]] = {
    "instance_a": {
        "num_cities": 9,
        "description": "Small exact-solvable instance (9 cities on 100x100 grid).",
    },
    "instance_b": {
        "num_cities": 28,
        "description": "Medium benchmark instance (28 cities on 100x100 grid).",
    },
    "instance_c": {
        "num_cities": 75,
        "description": "Large benchmark instance (75 cities on 100x100 grid).",
    },
    "instance_d": {
        "num_cities": 28,
        "description": "Constrained variant of Instance B (28 cities with 3 deterministic blocked edges).",
    },
}


def generate_coordinates(
    num_cities: int,
    seed: int = DEFAULT_SEED,
    grid_min: float = GRID_MIN,
    grid_max: float = GRID_MAX,
) -> np.ndarray:
    """Generate reproducible 2D coordinates in ``[grid_min, grid_max)`` using ``PCG64``."""
    if num_cities < 1:
        raise ValueError(f"num_cities must be >= 1, got {num_cities}.")
    rng = np.random.default_rng(seed)
    return rng.uniform(grid_min, grid_max, size=(num_cities, 2)).astype(np.float64)


def _select_deterministic_blocked_edges(
    num_cities: int,
    distance_matrix: np.ndarray,
    count: int = 3,
) -> frozenset[tuple[int, int]]:
    """Select ``count`` deterministic blocked edges that preserve Hamiltonian feasibility.

    The canonical cycle ``[0, 1, ..., n-1, 0]`` is kept completely unblocked so at least
    one valid tour is guaranteed to exist. Among all remaining non-cycle edges, the
    ``count`` shortest edges are selected deterministically (tie-broken by vertex indices)
    so the constraint meaningfully affects greedy/heuristic choices.
    """
    cycle_edges = {
        canonical_edge(i, (i + 1) % num_cities) for i in range(num_cities)
    }
    candidates: list[tuple[float, int, int]] = []
    for u in range(num_cities):
        for v in range(u + 1, num_cities):
            edge = (u, v)
            if edge not in cycle_edges:
                candidates.append((float(distance_matrix[u, v]), u, v))

    candidates.sort(key=lambda item: (item[0], item[1], item[2]))
    if len(candidates) < count:
        raise ValueError(
            f"Not enough non-cycle edges ({len(candidates)}) to block {count} edges."
        )
    return frozenset((u, v) for _, u, v in candidates[:count])


def generate_instance(
    name: str,
    num_cities: int,
    seed: int = DEFAULT_SEED,
    grid_min: float = GRID_MIN,
    grid_max: float = GRID_MAX,
    blocked_edges: Sequence[tuple[int, int]] | None = None,
) -> TSPGraph:
    """Generate a single ``TSPGraph`` instance with full reproducibility metadata."""
    coords = generate_coordinates(
        num_cities=num_cities, seed=seed, grid_min=grid_min, grid_max=grid_max
    )
    dist = build_euclidean_distance_matrix(coords)
    blocked = (
        frozenset(canonical_edge(int(u), int(v)) for u, v in blocked_edges)
        if blocked_edges is not None
        else frozenset()
    )
    metadata = {
        "seed": seed,
        "rng": "numpy.random.default_rng (PCG64)",
        "grid_bounds": [grid_min, grid_max],
        "distance_metric": "euclidean_2d",
        "floating_point_policy": FLOAT_POLICY,
        "blocked_edge_count": len(blocked),
    }
    return TSPGraph(
        name=name,
        coordinates=coords,
        distance_matrix=dist,
        blocked_edges=blocked,
        metadata=metadata,
    )


def generate_all_instances(seed: int = DEFAULT_SEED) -> dict[str, TSPGraph]:
    """Generate Instances A, B, C, and D deterministically from ``seed``."""
    instance_a = generate_instance(
        name="instance_a", num_cities=9, seed=seed
    )
    instance_b = generate_instance(
        name="instance_b", num_cities=28, seed=seed
    )
    instance_c = generate_instance(
        name="instance_c", num_cities=75, seed=seed
    )

    blocked_d = _select_deterministic_blocked_edges(
        num_cities=instance_b.num_cities,
        distance_matrix=instance_b.distance_matrix,
        count=3,
    )
    instance_d = TSPGraph(
        name="instance_d",
        coordinates=instance_b.coordinates.copy(),
        distance_matrix=instance_b.distance_matrix.copy(),
        blocked_edges=blocked_d,
        metadata={
            **instance_b.metadata,
            "base_instance": "instance_b",
            "blocked_edge_count": len(blocked_d),
            "blocked_edge_selection": "3 shortest non-canonical-cycle edges",
        },
    )

    # Sanity check: canonical cycle must remain valid for Instance D
    canonical_tour = list(range(instance_d.num_cities)) + [0]
    if not is_valid_tour(canonical_tour, instance_d):
        raise RuntimeError("Generated Instance D has no valid canonical tour.")

    return {
        "instance_a": instance_a,
        "instance_b": instance_b,
        "instance_c": instance_c,
        "instance_d": instance_d,
    }


def save_instance(graph: TSPGraph, path: Path | str) -> Path:
    """Save a ``TSPGraph`` instance to a formatted JSON file."""
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    with target.open("w", encoding="utf-8") as fh:
        json.dump(graph.to_dict(), fh, indent=2)
    return target


def load_instance(path: Path | str) -> TSPGraph:
    """Load a ``TSPGraph`` instance from a JSON file."""
    target = Path(path)
    with target.open("r", encoding="utf-8") as fh:
        payload = json.load(fh)
    return TSPGraph.from_dict(payload)


def save_all_instances(
    output_dir: Path | str, seed: int = DEFAULT_SEED
) -> dict[str, Path]:
    """Generate and save Instances A-D as ``instance_{a,b,c,d}.json``."""
    out_path = Path(output_dir)
    instances = generate_all_instances(seed=seed)
    paths: dict[str, Path] = {}
    for name, graph in instances.items():
        paths[name] = save_instance(graph, out_path / f"{name}.json")
    return paths
