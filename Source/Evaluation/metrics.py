"""
Performance Evaluation Metrics Module
Drosophila-Inspired Sustainable Route Selection Project

Implements Section 6 core evaluation metrics:
- Distance D, Duration T, Mean Speed V, Estimated CO2
- Detour ratio I = D / straight_line_distance (Haversine)
- Optimality ratios: O_D = D / D_min, O_T = T / T_min, O_CO2 = E / E_min
- Agreement with baselines (B1 shortest, B2 fastest, B3 lowest CO2, B5 geometric)
- Selection consistency K across multiple noise seeds
- Steering effort of M1 and its correlation with detour ratio
"""

import math
from typing import List, Dict, Any, Tuple, Optional
import pandas as pd
import numpy as np


def haversine_distance_km(coord1: List[float], coord2: List[float]) -> float:
    """Calculate the great-circle distance in kilometers between two [lon, lat] coordinates."""
    lon1, lat1 = math.radians(coord1[0]), math.radians(coord1[1])
    lon2, lat2 = math.radians(coord2[0]), math.radians(coord2[1])

    dlat = lat2 - lat1
    dlon = lon2 - lon1

    a = math.sin(dlat / 2.0) ** 2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon / 2.0) ** 2
    c = 2.0 * math.asin(math.sqrt(a))
    r_earth = 6371.0  # Earth radius in kilometers

    return round(c * r_earth, 3)


def compute_route_metrics(route: Dict[str, Any]) -> Dict[str, Any]:
    """Compute intrinsic geometric and operational metrics for an individual route."""
    origin_coord = route.get("origin_coords")
    dest_coord = route.get("destination_coords")

    dist = route.get("distance_km", 0.0)
    dur = route.get("duration_min", 0.0)
    co2 = route.get("estimated_co2_kg", 0.0)

    # Detour ratio I = D / straight_line_distance
    if origin_coord and dest_coord:
        d_straight = haversine_distance_km(origin_coord, dest_coord)
    elif route.get("geometry_coords"):
        coords = route["geometry_coords"]
        d_straight = haversine_distance_km(coords[0], coords[-1])
    else:
        d_straight = dist

    detour_ratio = round(dist / d_straight, 3) if d_straight > 0 else 1.0
    mean_speed = round(dist / (dur / 60.0), 2) if dur > 0 else 0.0

    return {
        "route_id": route["route_id"],
        "distance_km": dist,
        "duration_min": dur,
        "mean_speed_kmh": mean_speed,
        "estimated_co2_kg": co2,
        "straight_line_dist_km": d_straight,
        "detour_ratio": detour_ratio
    }


def compare_all_methods(
    routes: List[Dict[str, Any]],
    m1_seed: int = 42,
    m0_seed: int = 42,
    b4_seed: int = 42,
    scenario_id: str = "S1"
) -> Dict[str, Any]:
    """
    Execute all methods (B1-B5, M0, M1) on the candidate route set and compute
    standardized evaluation metrics, optimality ratios, and agreement flags.
    """
    from Source.Model.baselines import (
        select_shortest_route,
        select_fastest_route,
        select_lowest_co2_route,
        select_random_route,
        select_geometric_heading_rule
    )
    from Source.Model.m1_cx_steering import CXSteeringSNN
    from Source.Model.m0_weighted_snn import WeightedCostSNN

    # 1. Run Baselines
    b1 = select_shortest_route(routes)
    b2 = select_fastest_route(routes)
    b3 = select_lowest_co2_route(routes)
    b4 = select_random_route(routes, seed=b4_seed)
    b5 = select_geometric_heading_rule(routes, time_weighted=True)

    # 2. Run SNN Models
    m0_model = WeightedCostSNN(seed=m0_seed)
    m0 = m0_model.select_route(routes)

    m1_model = CXSteeringSNN(seed=m1_seed, mode="base")
    m1 = m1_model.select_route(routes)

    m1_pfl2_model = CXSteeringSNN(seed=m1_seed, mode="pfl2")
    m1_pfl2 = m1_pfl2_model.select_route(routes)

    # Minimum values across the candidate set for optimality ratio calculations
    min_dist = min(r["distance_km"] for r in routes)
    min_dur = min(r["duration_min"] for r in routes)
    min_co2 = min(r["estimated_co2_kg"] for r in routes)

    all_methods = [
        ("B1", "Shortest Path", b1["selected_route"], b1),
        ("B2", "Fastest Path", b2["selected_route"], b2),
        ("B3", "Lowest-CO2", b3["selected_route"], b3),
        ("B4", "Random Choice", b4["selected_route"], b4),
        ("B5", "Geometric Heading Rule", b5["selected_route"], b5),
        ("M0", "Weighted-Cost SNN", m0["selected_route"], m0),
        ("M1", "CX Steering SNN (Base PFL3)", m1["selected_route"], m1),
        ("M1_PFL2", "CX Steering SNN (PFL2 Compensated)", m1_pfl2["selected_route"], m1_pfl2)
    ]

    records = []
    for mid, mname, r, raw_res in all_methods:
        metrics = compute_route_metrics(r)

        # Optimality ratios: O_D, O_T, O_CO2 (1.00 = optimal)
        o_d = round(metrics["distance_km"] / min_dist, 3) if min_dist > 0 else 1.0
        o_t = round(metrics["duration_min"] / min_dur, 3) if min_dur > 0 else 1.0
        o_co2 = round(metrics["estimated_co2_kg"] / min_co2, 3) if min_co2 > 0 else 1.0

        # Percentage differences relative to minimum reference
        p_d = round(((metrics["distance_km"] - min_dist) / min_dist) * 100.0, 2) if min_dist > 0 else 0.0
        p_t = round(((metrics["duration_min"] - min_dur) / min_dur) * 100.0, 2) if min_dur > 0 else 0.0
        p_co2 = round(((metrics["estimated_co2_kg"] - min_co2) / min_co2) * 100.0, 2) if min_co2 > 0 else 0.0

        # Evaluate route through M1 model to get backward duration ratio
        ev_m1 = m1_model.evaluate_route(r)

        records.append({
            "Scenario ID": scenario_id,
            "Method ID": mid,
            "Method Name": mname,
            "Selected Route ID": r["route_id"],
            "Distance (km)": metrics["distance_km"],
            "Duration (min)": metrics["duration_min"],
            "Mean Speed (km/h)": metrics["mean_speed_kmh"],
            "Estimated CO2 (kg)": metrics["estimated_co2_kg"],
            "Detour Ratio": metrics["detour_ratio"],
            "Opt Ratio Distance (O_D)": o_d,
            "Opt Ratio Duration (O_T)": o_t,
            "Opt Ratio CO2 (O_CO2)": o_co2,
            "Diff vs Shortest (%)": p_d,
            "Diff vs Fastest (%)": p_t,
            "Diff vs Min-CO2 (%)": p_co2,
            "Agrees with Shortest (B1)": "Yes" if r["route_id"] == b1["selected_route_id"] else "No",
            "Agrees with Fastest (B2)": "Yes" if r["route_id"] == b2["selected_route_id"] else "No",
            "Agrees with Min-CO2 (B3)": "Yes" if r["route_id"] == b3["selected_route_id"] else "No",
            "Agrees with Geometric (B5)": "Yes" if r["route_id"] == b5["selected_route_id"] else "No",
            "Backward Time Ratio (%)": round(ev_m1["backward_time_ratio"] * 100.0, 1),
            "M1 Effort Base": round(ev_m1["effort_base"], 4),
            "M1 Effort PFL2": round(ev_m1["effort_pfl2"], 4)
        })

    summary_df = pd.DataFrame(records)

    return {
        "scenario_id": scenario_id,
        "summary_table": summary_df,
        "b1_result": b1,
        "b2_result": b2,
        "b3_result": b3,
        "b4_result": b4,
        "b5_result": b5,
        "m0_result": m0,
        "m1_result": m1,
        "m1_pfl2_result": m1_pfl2
    }


def evaluate_seed_consistency(
    routes: List[Dict[str, Any]],
    seeds: Optional[List[int]] = None,
    noise_std: float = 0.10
) -> Dict[str, Any]:
    """
    Evaluate M1 selection consistency K across multiple noise seeds [Section 6].
    Measures selection frequency F(r) and overall stability under a specified noise level.
    """
    from Source.Model.m1_cx_steering import CXSteeringSNN

    if seeds is None:
        seeds = list(range(1, 21))  # 20 seeds by default

    selections = []
    for s in seeds:
        model = CXSteeringSNN(seed=s, noise_std=noise_std)
        res = model.select_route(routes)
        selections.append(res["selected_route_id"])

    # Compute frequency of each choice
    counts = pd.Series(selections).value_counts().to_dict()
    dominant_route = max(counts, key=counts.get)
    consistency_rate = round(counts[dominant_route] / len(seeds), 3)

    return {
        "seeds_tested": len(seeds),
        "noise_std": noise_std,
        "selection_counts": counts,
        "dominant_route": dominant_route,
        "consistency_rate_K": consistency_rate
    }
