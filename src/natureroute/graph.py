"""Graph and TSP instance representation for NatureRoute ACO."""

from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import Any, Iterable

import numpy as np


def canonical_edge(u: int, v: int) -> tuple[int, int]:
    """Return the canonical undirected representation of an edge (u, v)."""
    return (u, v) if u <= v else (v, u)


def build_euclidean_distance_matrix(coordinates: np.ndarray) -> np.ndarray:
    """Compute the symmetric n x n Euclidean distance matrix in IEEE-754 float64.

    Uses ``np.hypot`` on coordinate differences, guarantees exact symmetry
    ``d[i, j] == d[j, i]`` and zero diagonal ``d[i, i] == 0.0``.
    """
    coords = np.asarray(coordinates, dtype=np.float64)
    if coords.ndim != 2 or coords.shape[1] != 2:
        raise ValueError(f"Expected coordinates of shape (n, 2), got {coords.shape}.")
    if coords.shape[0] < 1:
        raise ValueError("Coordinates must contain at least one city.")

    diff = coords[:, np.newaxis, :] - coords[np.newaxis, :, :]
    dist = np.hypot(diff[:, :, 0], diff[:, :, 1]).astype(np.float64)
    # Enforce exact symmetry and zero diagonal against any floating-point asymmetry.
    dist = 0.5 * (dist + dist.T)
    np.fill_diagonal(dist, 0.0)
    return dist


@dataclass(frozen=True)
class TSPGraph:
    """Immutable representation of a Euclidean TSP instance with optional blocked edges.

    Attributes:
        name: Human-readable instance identifier (e.g., ``"instance_a"``).
        coordinates: ``(n, 2)`` array of 2D city coordinates in ``float64``.
        distance_matrix: ``(n, n)`` symmetric Euclidean distance matrix in ``float64``.
        blocked_edges: Canonicalized undirected edges ``(u, v)`` with ``u < v`` that
            cannot be traversed.
        metadata: Dictionary of generation parameters (seed, grid bounds, etc.).
    """

    name: str
    coordinates: np.ndarray
    distance_matrix: np.ndarray
    blocked_edges: frozenset[tuple[int, int]] = field(default_factory=frozenset)
    metadata: dict[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        coords = np.asarray(self.coordinates, dtype=np.float64)
        dist = np.asarray(self.distance_matrix, dtype=np.float64)
        if coords.ndim != 2 or coords.shape[1] != 2:
            raise ValueError(f"Invalid coordinates shape: {coords.shape}")
        n = coords.shape[0]
        if dist.shape != (n, n):
            raise ValueError(
                f"Distance matrix shape {dist.shape} does not match {n} cities."
            )
        if not np.allclose(dist, dist.T, rtol=0.0, atol=1e-12):
            raise ValueError("Distance matrix must be symmetric.")
        if not np.allclose(np.diag(dist), 0.0, rtol=0.0, atol=1e-12):
            raise ValueError("Distance matrix diagonal must be zero.")

        canonical_blocked: set[tuple[int, int]] = set()
        for u, v in self.blocked_edges:
            if not (0 <= u < n and 0 <= v < n):
                raise ValueError(f"Blocked edge ({u}, {v}) out of bounds for n={n}.")
            if u == v:
                raise ValueError(f"Self-loop ({u}, {v}) cannot be a blocked edge.")
            canonical_blocked.add(canonical_edge(int(u), int(v)))

        coords.setflags(write=False)
        dist.setflags(write=False)
        object.__setattr__(self, "coordinates", coords)
        object.__setattr__(self, "distance_matrix", dist)
        object.__setattr__(self, "blocked_edges", frozenset(canonical_blocked))

    @property
    def num_cities(self) -> int:
        """Return the number of cities in the instance."""
        return int(self.coordinates.shape[0])

    def is_edge_blocked(self, u: int, v: int) -> bool:
        """Return True if the undirected edge between ``u`` and ``v`` is blocked."""
        return canonical_edge(u, v) in self.blocked_edges

    def distance(self, u: int, v: int) -> float:
        """Return the Euclidean distance between cities ``u`` and ``v``."""
        return float(self.distance_matrix[u, v])

    def effective_distance(self, u: int, v: int) -> float:
        """Return ``math.inf`` if edge ``(u, v)`` is blocked, else Euclidean distance."""
        if self.is_edge_blocked(u, v):
            return math.inf
        return float(self.distance_matrix[u, v])

    def neighbors(self, u: int) -> list[int]:
        """Return all unblocked neighbor city indices for city ``u``."""
        n = self.num_cities
        if not (0 <= u < n):
            raise IndexError(f"City index {u} out of range [0, {n}).")
        return [v for v in range(n) if v != u and not self.is_edge_blocked(u, v)]

    def to_dict(self) -> dict[str, Any]:
        """Serialize this graph to a JSON-compatible dictionary."""
        return {
            "name": self.name,
            "num_cities": self.num_cities,
            "coordinates": self.coordinates.tolist(),
            "distance_matrix": self.distance_matrix.tolist(),
            "blocked_edges": [list(edge) for edge in sorted(self.blocked_edges)],
            "metadata": dict(self.metadata),
        }

    @classmethod
    def from_dict(cls, payload: dict[str, Any]) -> TSPGraph:
        """Deserialize a ``TSPGraph`` from a dictionary."""
        coords = np.asarray(payload["coordinates"], dtype=np.float64)
        dist = (
            np.asarray(payload["distance_matrix"], dtype=np.float64)
            if "distance_matrix" in payload
            else build_euclidean_distance_matrix(coords)
        )
        blocked_raw: Iterable[Iterable[int]] = payload.get("blocked_edges", [])
        blocked = frozenset(canonical_edge(int(e[0]), int(e[1])) for e in blocked_raw)
        return cls(
            name=str(payload["name"]),
            coordinates=coords,
            distance_matrix=dist,
            blocked_edges=blocked,
            metadata=dict(payload.get("metadata", {})),
        )
