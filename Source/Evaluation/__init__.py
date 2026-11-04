"""
Evaluation Package: Drosophila-Inspired Sustainable Route Selection
Provides metric calculators, multi-method comparison tables, and seed consistency evaluation.
"""

from .metrics import (
    haversine_distance_km,
    compute_route_metrics,
    compare_all_methods,
    evaluate_seed_consistency
)

__all__ = [
    "haversine_distance_km",
    "compute_route_metrics",
    "compare_all_methods",
    "evaluate_seed_consistency"
]
