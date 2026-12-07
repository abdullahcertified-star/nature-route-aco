"""NatureRoute ACO: Ant Colony Optimization for the Traveling Salesperson Problem."""

from natureroute.aco import ACOResult, solve_aco
from natureroute.dataset import (
    DEFAULT_SEED,
    generate_all_instances,
    generate_instance,
    load_instance,
    save_all_instances,
    save_instance,
)
from natureroute.graph import TSPGraph, build_euclidean_distance_matrix, canonical_edge
from natureroute.local_search import TwoOptResult, two_opt
from natureroute.tour import (
    TourValidationError,
    is_valid_tour,
    tour_length,
    validate_tour,
)

__version__ = "0.1.0"

__all__ = [
    "ACOResult",
    "DEFAULT_SEED",
    "TSPGraph",
    "TourValidationError",
    "TwoOptResult",
    "__version__",
    "build_euclidean_distance_matrix",
    "canonical_edge",
    "generate_all_instances",
    "generate_instance",
    "is_valid_tour",
    "load_instance",
    "save_all_instances",
    "save_instance",
    "solve_aco",
    "tour_length",
    "two_opt",
    "validate_tour",
]
