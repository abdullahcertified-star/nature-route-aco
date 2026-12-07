"""Baseline TSP solvers (exact and classical heuristics) for NatureRoute ACO."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass(frozen=True)
class BaselineResult:
    """Standardized result container for baseline TSP solvers.

    Attributes:
        algorithm: Identifier of the baseline solver (e.g., ``"held_karp"``).
        tour: Valid TSP tour in ``[v0, v1, ..., v_{n-1}, v0]`` format.
        length: Total Euclidean tour length in IEEE-754 ``float64``.
        runtime_seconds: Wall-clock execution time in seconds.
        metadata: Optional solver-specific diagnostics (e.g., states evaluated).
    """

    algorithm: str
    tour: list[int]
    length: float
    runtime_seconds: float
    metadata: dict[str, Any] = field(default_factory=dict)


class NoValidTourError(ValueError):
    """Raised when no feasible Hamiltonian tour exists or is found."""


from natureroute.baselines.brute_force import (  # noqa: E402
    MAX_BRUTE_FORCE_CITIES,
    solve_brute_force,
)
from natureroute.baselines.held_karp import (  # noqa: E402
    MAX_HELD_KARP_CITIES,
    solve_held_karp,
)
from natureroute.baselines.nearest_neighbour import (  # noqa: E402
    solve_nearest_neighbour,
    solve_nearest_neighbour_multistart,
)

__all__ = [
    "BaselineResult",
    "MAX_BRUTE_FORCE_CITIES",
    "MAX_HELD_KARP_CITIES",
    "NoValidTourError",
    "solve_brute_force",
    "solve_held_karp",
    "solve_nearest_neighbour",
    "solve_nearest_neighbour_multistart",
]
