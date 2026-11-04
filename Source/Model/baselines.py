"""
Conventional and Geometric Baseline Selection Methods
Drosophila-Inspired Sustainable Route Selection Project

Implements comparison baselines B1 through B5 as specified in project documentation:
- B1: Shortest route (minimum distance)
- B2: Fastest route (minimum travel time)
- B3: Lowest-CO2 route (minimum estimated CO2 emissions)
- B4: Random choice (reproducible with seeded pseudorandom generator)
- B5: Geometric heading-error rule (neuron-free reference for M1)
"""

import math
import random
from typing import List, Dict, Any, Optional


def circular_diff_deg(angle1_deg: float, angle2_deg: float) -> float:
    """
    Calculate the minimal signed angular difference (angle1 - angle2) in range [-180, 180] degrees.
    Positive value means angle1 is clockwise (to the right) relative to angle2.
    """
    diff = (angle1_deg - angle2_deg + 180.0) % 360.0 - 180.0
    return diff


def select_shortest_route(routes: List[Dict[str, Any]]) -> Dict[str, Any]:
    """B1 Baseline: Select candidate route with minimum distance (km)."""
    if not routes:
        raise ValueError("Route list is empty.")
    selected = min(routes, key=lambda r: r["distance_km"])
    return {
        "method_id": "B1",
        "method_name": "Shortest Route",
        "selected_route_id": selected["route_id"],
        "selected_route": selected,
        "score_value": selected["distance_km"],
        "score_unit": "km"
    }


def select_fastest_route(routes: List[Dict[str, Any]]) -> Dict[str, Any]:
    """B2 Baseline: Select candidate route with minimum travel time (minutes)."""
    if not routes:
        raise ValueError("Route list is empty.")
    selected = min(routes, key=lambda r: r["duration_min"])
    return {
        "method_id": "B2",
        "method_name": "Fastest Route",
        "selected_route_id": selected["route_id"],
        "selected_route": selected,
        "score_value": selected["duration_min"],
        "score_unit": "minutes"
    }


def select_lowest_co2_route(routes: List[Dict[str, Any]]) -> Dict[str, Any]:
    """B3 Baseline: Select candidate route with lowest estimated CO2 emissions (kg CO2)."""
    if not routes:
        raise ValueError("Route list is empty.")
    selected = min(routes, key=lambda r: r["estimated_co2_kg"])
    return {
        "method_id": "B3",
        "method_name": "Lowest-CO2 Route",
        "selected_route_id": selected["route_id"],
        "selected_route": selected,
        "score_value": selected["estimated_co2_kg"],
        "score_unit": "kg CO2"
    }


def select_random_route(routes: List[Dict[str, Any]], seed: int = 42) -> Dict[str, Any]:
    """B4 Baseline: Select candidate route uniformly at random using fixed seed for reproducibility."""
    if not routes:
        raise ValueError("Route list is empty.")
    rng = random.Random(seed)
    selected = rng.choice(routes)
    return {
        "method_id": "B4",
        "method_name": "Random Choice",
        "selected_route_id": selected["route_id"],
        "selected_route": selected,
        "score_value": seed,
        "score_unit": "seed"
    }


def compute_route_geometric_heading_error(route: Dict[str, Any], time_weighted: bool = True) -> float:
    """
    Calculate the mean absolute angular error between segment heading (theta_i)
    and destination goal bearing (g_i) across all steps of the route.
    
    If time_weighted=True, weights each step's angular error by the step duration.
    """
    steps = route.get("steps", [])
    if not steps:
        # Fallback to initial heading vs destination bearing
        theta = route.get("initial_heading_deg", 0.0)
        goal = route.get("destination_bearing_deg", 0.0)
        return abs(circular_diff_deg(theta, goal))

    total_error = 0.0
    total_weight = 0.0

    for step in steps:
        theta_i = step.get("heading_deg", 0.0)
        goal_i = step.get("goal_bearing_deg", route.get("destination_bearing_deg", 0.0))
        err = abs(circular_diff_deg(theta_i, goal_i))

        weight = step.get("duration_sec", 1.0) if time_weighted else 1.0
        if weight <= 0:
            weight = 1.0

        total_error += err * weight
        total_weight += weight

    return total_error / total_weight if total_weight > 0 else 0.0


def select_geometric_heading_rule(routes: List[Dict[str, Any]], time_weighted: bool = True) -> Dict[str, Any]:
    """
    B5 Baseline: Neuron-free geometric reference for M1.
    Selects the route with the smallest mean absolute heading-goal error.
    """
    if not routes:
        raise ValueError("Route list is empty.")

    route_errors = []
    for r in routes:
        err = compute_route_geometric_heading_error(r, time_weighted=time_weighted)
        route_errors.append((err, r))

    # Min error route
    route_errors.sort(key=lambda item: item[0])
    best_error, best_route = route_errors[0]

    return {
        "method_id": "B5",
        "method_name": "Geometric Heading-Error Rule",
        "selected_route_id": best_route["route_id"],
        "selected_route": best_route,
        "score_value": round(best_error, 2),
        "score_unit": "degrees_mean_error",
        "all_scores": {r["route_id"]: round(err, 2) for err, r in route_errors}
    }


def compute_route_total_turning(route: Dict[str, Any]) -> float:
    """Calculate the cumulative absolute change in bearing (degrees) along the route."""
    steps = route.get("steps", [])
    if len(steps) < 2:
        return 0.0

    total_turn = 0.0
    for i in range(1, len(steps)):
        th_prev = steps[i - 1].get("heading_deg", 0.0)
        th_curr = steps[i].get("heading_deg", 0.0)
        d_th = abs(circular_diff_deg(th_curr, th_prev))
        total_turn += d_th
    return total_turn


def select_total_turning_baseline(routes: List[Dict[str, Any]]) -> Dict[str, Any]:
    """B6 Baseline: Select candidate route with minimum total absolute turning (degrees)."""
    if not routes:
        raise ValueError("Route list is empty.")
    scored = []
    for r in routes:
        t = compute_route_total_turning(r)
        scored.append((t, r))
    scored.sort(key=lambda item: (item[0], item[1]["route_id"]))
    best_t, best_r = scored[0]
    return {
        "method_id": "B6",
        "method_name": "Min Total Turning",
        "selected_route_id": best_r["route_id"],
        "selected_route": best_r,
        "score_value": round(best_t, 2),
        "score_unit": "degrees_total_turn",
        "all_scores": {r["route_id"]: round(t, 2) for t, r in scored}
    }


def select_turn_density_baseline(routes: List[Dict[str, Any]]) -> Dict[str, Any]:
    """B7 Baseline: Select candidate route with minimum turn density (degrees per km)."""
    if not routes:
        raise ValueError("Route list is empty.")
    scored = []
    for r in routes:
        t = compute_route_total_turning(r)
        dist = max(1e-3, r.get("distance_km", 1.0))
        density = t / dist
        scored.append((density, r))
    scored.sort(key=lambda item: (item[0], item[1]["route_id"]))
    best_d, best_r = scored[0]
    return {
        "method_id": "B7",
        "method_name": "Min Turn Density",
        "selected_route_id": best_r["route_id"],
        "selected_route": best_r,
        "score_value": round(best_d, 2),
        "score_unit": "deg_per_km",
        "all_scores": {r["route_id"]: round(d, 2) for d, r in scored}
    }


def select_fixed_goal_heading_rule(routes: List[Dict[str, Any]], time_weighted: bool = True) -> Dict[str, Any]:
    """
    B8 Baseline: Fixed-goal heading-error rule (geometric counterpart of G0).
    Evaluates angular deviation against a single fixed origin->destination goal bearing.
    """
    if not routes:
        raise ValueError("Route list is empty.")
    scored = []
    for r in routes:
        g0 = r.get("destination_bearing_deg", 0.0)
        steps = r.get("steps", [])
        tot_err = 0.0
        tot_w = 0.0
        for s in steps:
            th = s.get("heading_deg", 0.0)
            err = abs(circular_diff_deg(th, g0))
            w = s.get("duration_sec", 1.0) if time_weighted else s.get("distance_km", 0.1)
            tot_err += err * w
            tot_w += w
        mean_err = tot_err / tot_w if tot_w > 0 else 0.0
        scored.append((mean_err, r))
    scored.sort(key=lambda item: (item[0], item[1]["route_id"]))
    best_err, best_r = scored[0]
    return {
        "method_id": "B8",
        "method_name": "Fixed-Goal Heading-Error Rule (G0 Reference)",
        "selected_route_id": best_r["route_id"],
        "selected_route": best_r,
        "score_value": round(best_err, 2),
        "score_unit": "degrees_mean_error",
        "all_scores": {r["route_id"]: round(e, 2) for e, r in scored}
    }


def evaluate_all_baselines(routes: List[Dict[str, Any]], seed: int = 42) -> Dict[str, Any]:
    """Run all baseline methods (B1-B8) on the candidate route set."""
    return {
        "B1_shortest": select_shortest_route(routes),
        "B2_fastest": select_fastest_route(routes),
        "B3_lowest_co2": select_lowest_co2_route(routes),
        "B4_random": select_random_route(routes, seed=seed),
        "B5_geometric": select_geometric_heading_rule(routes, time_weighted=True),
        "B6_total_turning": select_total_turning_baseline(routes),
        "B7_turn_density": select_turn_density_baseline(routes),
        "B8_fixed_goal": select_fixed_goal_heading_rule(routes, time_weighted=True)
    }
