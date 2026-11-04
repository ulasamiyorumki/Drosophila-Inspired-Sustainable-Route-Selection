"""
Complete Benchmark Evaluation Protocol (Task T10)
Drosophila-Inspired Sustainable Route Selection Project

Executes the frozen experiment plan (docs/experiment_plan.md) over 32 clean scenarios:
- Baselines: B1 (Shortest), B2 (Fastest), B4 (Random), B5 (Geometric), B6 (Total Turn), B7 (Turn Density), B8 (Fixed Goal)
- Biological Conditions:
    C1: M1-v0 (Abstract H0 + G1 + W_abs + P0)
    C2: Dynamic Attractor (H1 + G1 + W_abs + P0)
    C3: Fixed Stored Goal (H0 + G0 + W_abs + P0)
    C4: Connectome-Constrained (H0 + G1 + W_conn + P0)
    C5: Shuffled Control (H0 + G1 + W_shuf + P0)
    C6: PFL2-Compensated (H0 + G1 + W_abs + P1, alpha=1.0)
    C7: Congruence Readout (H0 + G1 + W_abs + P0 + R_B)

Outputs all result tables directly to CSV files for transparent reporting without hand-typed numbers.
"""

import math
import sys
import glob
import json
from pathlib import Path
from typing import List, Dict, Any
import numpy as np
import pandas as pd

# Ensure repo root is on sys.path
_repo_root = Path(__file__).resolve().parent.parent
if str(_repo_root) not in sys.path:
    sys.path.insert(0, str(_repo_root))

from Source.API.openrouterservice import OpenRouteServiceClient
from Source.Evaluation.metrics import haversine_distance_km
from Source.Model.baselines import (
    select_shortest_route,
    select_fastest_route,
    select_random_route,
    select_geometric_heading_rule,
    select_total_turning_baseline,
    select_turn_density_baseline,
    select_fixed_goal_heading_rule,
    circular_diff_deg
)
from Source.Model.m1_v0_cx_steering import CXSteeringSNN as CX_v0
from Source.Model.m1_ring_attractor import RingAttractorHeading
from Source.Model.m1_cx_connectome import ConnectomePFLModel


def load_t10_scenarios() -> List[Dict[str, Any]]:
    client = OpenRouteServiceClient()
    seen = set()
    scenarios = []

    for path in sorted(glob.glob("Source/API/snapshots/*.json")):
        with open(path) as f:
            d = json.load(f)
        meta = d.get("_metadata", {})
        coords = meta.get("coordinates")
        if not coords or len(coords) != 2:
            continue
        c1, c2 = coords[0], coords[1]
        d_straight = haversine_distance_km(c1, c2)
        if d_straight < 2.0:
            continue  # Exclude invalid < 2.0 km pairs (e.g. former S04 at 0.35 km)
        key = (round(c1[0], 3), round(c1[1], 3), round(c2[0], 3), round(c2[1], 3))
        if key in seen:
            continue

        routes = client.parse_routes(d)
        distinct = []
        for r in routes:
            is_dup = False
            for ex in distinct:
                d_base = max(1e-3, min(r["distance_km"], ex["distance_km"]))
                t_base = max(1e-3, min(r["duration_min"], ex["duration_min"]))
                if (abs(r["distance_km"] - ex["distance_km"]) / d_base < 0.01) and (abs(r["duration_min"] - ex["duration_min"]) / t_base < 0.01):
                    is_dup = True
                    break
            if not is_dup:
                distinct.append(r)

        if len(distinct) >= 2:
            seen.add(key)
            for idx, r in enumerate(distinct):
                r["route_id"] = f"R{idx+1}"
            sid = f"S{len(scenarios)+1:02d}"
            detours = [r["distance_km"] / d_straight for r in distinct]
            scenarios.append({
                "scenario_id": sid,
                "c1": c1,
                "c2": c2,
                "d_straight_km": round(d_straight, 2),
                "routes": distinct,
                "detours": detours,
                "is_high_detour": max(detours) > 2.0
            })

    return scenarios


def evaluate_c1_m1_v0(routes, weight_by="time"):
    m = CX_v0(seed=42, noise_std=0.0)
    scored = []
    for r in routes:
        steps = r.get("steps", [])
        tot_eff = 0.0
        tot_w = 0.0
        for s in steps:
            dur = s.get("duration_sec", 1.0)
            dist = s.get("distance_km", 0.1)
            w = dur if weight_by == "time" else dist
            th = s.get("heading_deg", 0.0)
            g = s.get("goal_bearing_deg", r.get("destination_bearing_deg", 0.0))
            res = m.simulate_segment(th, g, dur)
            tot_eff += res["mean_abs_steering"] * w
            tot_w += w
        score = tot_eff / tot_w if tot_w > 0 else 0.0
        scored.append((score, r["route_id"]))
    scored.sort(key=lambda item: (item[0], item[1]))
    return scored[0][1]


def evaluate_c2_dynamic_heading(routes):
    m_pfl = CX_v0(seed=42, noise_std=0.0)
    scored = []
    for r in routes:
        steps = r.get("steps", [])
        if not steps:
            scored.append((0.0, r["route_id"]))
            continue
        init_th = math.radians(steps[0].get("heading_deg", 0.0))
        attractor = RingAttractorHeading(gain=1.0, drift_noise_std=0.01, seed=42)
        attractor.set_heading(init_th)

        tot_eff = 0.0
        tot_w = 0.0
        prev_th = init_th
        for s in steps:
            dur = s.get("duration_sec", 1.0)
            target_th = math.radians(s.get("heading_deg", 0.0))
            g_deg = s.get("goal_bearing_deg", r.get("destination_bearing_deg", 0.0))

            d_ang = (target_th - prev_th + np.pi) % (2 * np.pi) - np.pi
            omega = d_ang / dur if dur > 0 else 0.0
            attractor.step_angular_velocity(omega, min(dur, 0.1))
            current_int_heading = math.degrees(attractor.current_heading_rad)

            res = m_pfl.simulate_segment(current_int_heading, g_deg, dur)
            tot_eff += res["mean_abs_steering"] * dur
            tot_w += dur
            prev_th = target_th

        score = tot_eff / tot_w if tot_w > 0 else 0.0
        scored.append((score, r["route_id"]))
    scored.sort(key=lambda item: (item[0], item[1]))
    return scored[0][1]


def evaluate_c3_fixed_goal(routes):
    m = CX_v0(seed=42, noise_std=0.0)
    scored = []
    for r in routes:
        g0 = r.get("destination_bearing_deg", 0.0)
        steps = r.get("steps", [])
        tot_eff = 0.0
        tot_w = 0.0
        for s in steps:
            dur = s.get("duration_sec", 1.0)
            th = s.get("heading_deg", 0.0)
            res = m.simulate_segment(th, g0, dur)
            tot_eff += res["mean_abs_steering"] * dur
            tot_w += dur
        score = tot_eff / tot_w if tot_w > 0 else 0.0
        scored.append((score, r["route_id"]))
    scored.sort(key=lambda item: (item[0], item[1]))
    return scored[0][1]


def evaluate_c4_connectome(routes, is_shuffled=False, seed=42):
    m = ConnectomePFLModel(weight_scheme="normalized", is_shuffled=is_shuffled, shuffle_seed=seed)
    scored = []
    for r in routes:
        steps = r.get("steps", [])
        tot_eff = 0.0
        tot_w = 0.0
        for s in steps:
            dur = s.get("duration_sec", 1.0)
            th = math.radians(s.get("heading_deg", 0.0))
            g = math.radians(s.get("goal_bearing_deg", r.get("destination_bearing_deg", 0.0)))
            res = m.evaluate_angular_response(th, g)
            tot_eff += abs(res["steering_command"]) * dur
            tot_w += dur
        score = tot_eff / tot_w if tot_w > 0 else 0.0
        scored.append((score, r["route_id"]))
    scored.sort(key=lambda item: (item[0], item[1]))
    return scored[0][1]


def evaluate_c6_pfl2(routes, alpha=1.0):
    m = CX_v0(seed=42, noise_std=0.0, mode="pfl2", alpha_pfl2=alpha)
    scored = []
    for r in routes:
        ev = m.evaluate_route(r)
        scored.append((ev["effort_score"], r["route_id"]))
    scored.sort(key=lambda item: (item[0], item[1]))
    return scored[0][1]


def evaluate_c7_congruence(routes):
    m = CX_v0(seed=42, noise_std=0.0)
    scored = []
    for r in routes:
        steps = r.get("steps", [])
        if len(steps) < 2:
            scored.append((1.0, r["route_id"]))
            continue
        congruent_dur = 0.0
        total_dur = 0.0
        for i in range(1, len(steps)):
            dur = steps[i].get("duration_sec", 1.0)
            th_prev = steps[i - 1].get("heading_deg", 0.0)
            th_curr = steps[i].get("heading_deg", 0.0)
            g = steps[i].get("goal_bearing_deg", r.get("destination_bearing_deg", 0.0))

            road_turn = circular_diff_deg(th_curr, th_prev)
            res = m.simulate_segment(th_curr, g, dur)
            steer = res["mean_steering"]

            # Congruence: does sign of steering match direction of road turn?
            if (steer * road_turn) > 0 or (abs(road_turn) < 2.0 and abs(steer) < 0.1):
                congruent_dur += dur
            total_dur += dur
        cong_ratio = congruent_dur / total_dur if total_dur > 0 else 0.0
        # Select route with highest congruence (lowest incongruence)
        scored.append((1.0 - cong_ratio, r["route_id"]))
    scored.sort(key=lambda item: (item[0], item[1]))
    return scored[0][1]


def run_t10_full_benchmark():
    out_dir = Path("Source/benchmark_results")
    out_dir.mkdir(parents=True, exist_ok=True)

    scenarios = load_t10_scenarios()
    print(f"Loaded {len(scenarios)} verified scenarios (d_straight >= 2.0 km).")

    records = []
    for sc in scenarios:
        sid = sc["scenario_id"]
        routes = sc["routes"]
        d_str = sc["d_straight_km"]
        is_high = sc["is_high_detour"]

        # Baselines B1-B8
        b1 = select_shortest_route(routes)["selected_route_id"]
        b2 = select_fastest_route(routes)["selected_route_id"]
        b4 = select_random_route(routes, seed=42)["selected_route_id"]
        b5 = select_geometric_heading_rule(routes, time_weighted=True)["selected_route_id"]
        b6 = select_total_turning_baseline(routes)["selected_route_id"]
        b7 = select_turn_density_baseline(routes)["selected_route_id"]
        b8 = select_fixed_goal_heading_rule(routes, time_weighted=True)["selected_route_id"]

        # Biological Conditions C1-C7
        c1_time = evaluate_c1_m1_v0(routes, "time")
        c1_dist = evaluate_c1_m1_v0(routes, "dist")
        c2 = evaluate_c2_dynamic_heading(routes)
        c3 = evaluate_c3_fixed_goal(routes)
        c4 = evaluate_c4_connectome(routes, is_shuffled=False)
        c5 = evaluate_c4_connectome(routes, is_shuffled=True, seed=42)
        c6 = evaluate_c6_pfl2(routes, alpha=1.0)
        c7 = evaluate_c7_congruence(routes)

        lowest_detour = min(routes, key=lambda r: r["distance_km"] / d_str)["route_id"]

        # Backward time ratio calculation
        def get_back(r_id):
            r = next(x for x in routes if x["route_id"] == r_id)
            steps = r.get("steps", [])
            b_dur = sum(s.get("duration_sec", 1.0) for s in steps if abs((abs(s.get("heading_deg", 0.0) - s.get("goal_bearing_deg", r.get("destination_bearing_deg", 0.0))) + 180.0) % 360.0 - 180.0) > 90.0)
            t_dur = sum(s.get("duration_sec", 1.0) for s in steps)
            return round((b_dur / t_dur * 100.0) if t_dur > 0 else 0.0, 1)

        has_tradeoff = (b1 != b2)

        records.append({
            "Scenario": sid,
            "Origin": f"[{sc['c1'][1]:.3f},{sc['c1'][0]:.3f}]",
            "Destination": f"[{sc['c2'][1]:.3f},{sc['c2'][0]:.3f}]",
            "D_Straight_km": d_str,
            "Alternatives": len(routes),
            "High_Detour": "Yes" if is_high else "No",
            "Has_Tradeoff": "Yes" if has_tradeoff else "No",
            "B1_Shortest": b1,
            "B2_Fastest": b2,
            "B4_Random": b4,
            "B5_Geom": b5,
            "B6_Turn": b6,
            "B7_TurnDens": b7,
            "B8_FixedGoal": b8,
            "C1_M1_Time": c1_time,
            "C1_M1_Dist": c1_dist,
            "C2_DynamicH1": c2,
            "C3_FixedGoalG0": c3,
            "C4_Connectome": c4,
            "C5_Shuffled": c5,
            "C6_PFL2": c6,
            "C7_Congruence": c7,
            "Lowest_Detour": lowest_detour,
            "C1_eq_B5": c1_time == b5,
            "C1_eq_B1": c1_time == b1,
            "C1_eq_B2": c1_time == b2,
            "B1_eq_B5": b1 == b5,
            "C1_eq_Lowest_Detour": c1_time == lowest_detour,
            "Back_B1_pct": get_back(b1),
            "Back_B5_pct": get_back(b5),
            "Back_C1_pct": get_back(c1_time)
        })

    df = pd.DataFrame(records)
    csv_path = out_dir / "t10_summary_32_scenarios.csv"
    df.to_csv(csv_path, index=False, encoding="utf-8-sig")

    print(f"\nSaved main evaluation table to: {csv_path}")

    # Compute Group Summary
    n_tot = len(df)
    df_tr = df[df["Has_Tradeoff"] == "Yes"]
    df_notr = df[df["Has_Tradeoff"] == "No"]
    n_tr = len(df_tr)
    n_notr = len(df_notr)

    summary_rows = []
    for gname, sub, n_g in [("All Scenarios", df, n_tot), ("Trade-off Scenarios (B1 != B2)", df_tr, n_tr), ("No-Trade-off Scenarios (B1 == B2)", df_notr, n_notr)]:
        summary_rows.append({
            "Cohort": gname,
            "Count": n_g,
            "C1_vs_B5": f"{(sub['C1_M1_Time'] == sub['B5_Geom']).sum()}/{n_g} ({(sub['C1_M1_Time'] == sub['B5_Geom']).mean()*100:.1f}%)",
            "C1_vs_B1": f"{(sub['C1_M1_Time'] == sub['B1_Shortest']).sum()}/{n_g} ({(sub['C1_M1_Time'] == sub['B1_Shortest']).mean()*100:.1f}%)",
            "C1_vs_B2": f"{(sub['C1_M1_Time'] == sub['B2_Fastest']).sum()}/{n_g} ({(sub['C1_M1_Time'] == sub['B2_Fastest']).mean()*100:.1f}%)",
            "B1_vs_B5": f"{(sub['B1_Shortest'] == sub['B5_Geom']).sum()}/{n_g} ({(sub['B1_Shortest'] == sub['B5_Geom']).mean()*100:.1f}%)",
            "C1_vs_B6_Turn": f"{(sub['C1_M1_Time'] == sub['B6_Turn']).sum()}/{n_g} ({(sub['C1_M1_Time'] == sub['B6_Turn']).mean()*100:.1f}%)",
            "C1_vs_B7_Dens": f"{(sub['C1_M1_Time'] == sub['B7_TurnDens']).sum()}/{n_g} ({(sub['C1_M1_Time'] == sub['B7_TurnDens']).mean()*100:.1f}%)",
            "C3_vs_B8_Fixed": f"{(sub['C3_FixedGoalG0'] == sub['B8_FixedGoal']).sum()}/{n_g} ({(sub['C3_FixedGoalG0'] == sub['B8_FixedGoal']).mean()*100:.1f}%)",
            "C1_eq_Lowest_Detour": f"{(sub['C1_eq_Lowest_Detour']).sum()}/{n_g} ({(sub['C1_eq_Lowest_Detour']).mean()*100:.1f}%)",
            "C1_Time_vs_Dist": f"{(sub['C1_M1_Time'] == sub['C1_M1_Dist']).sum()}/{n_g} ({(sub['C1_M1_Time'] == sub['C1_M1_Dist']).mean()*100:.1f}%)"
        })

    df_sum = pd.DataFrame(summary_rows)
    sum_csv = out_dir / "t10_cohort_summary.csv"
    df_sum.to_csv(sum_csv, index=False, encoding="utf-8-sig")

    print("\n--- COHORT SUMMARY TABLE ---")
    print(df_sum.to_string(index=False))

    # Ablation comparison: C1 vs C2..C7
    ablation_rows = []
    for cond_code, col in [("C2 (Dynamic Attractor H1)", "C2_DynamicH1"), ("C3 (Fixed Stored Goal G0)", "C3_FixedGoalG0"), ("C4 (Connectome Wiring)", "C4_Connectome"), ("C5 (Shuffled Control)", "C5_Shuffled"), ("C6 (PFL2 Compensated)", "C6_PFL2"), ("C7 (Congruence Readout)", "C7_Congruence")]:
        agree_c1 = (df["C1_M1_Time"] == df[col]).sum()
        agree_b5 = (df[col] == df["B5_Geom"]).sum()
        ablation_rows.append({
            "Condition": cond_code,
            "Agreement_with_C1_M1v0": f"{agree_c1}/{n_tot} ({agree_c1/n_tot*100:.1f}%)",
            "Agreement_with_B5_Geom": f"{agree_b5}/{n_tot} ({agree_b5/n_tot*100:.1f}%)"
        })

    df_abl = pd.DataFrame(ablation_rows)
    abl_csv = out_dir / "t10_ablation_comparison.csv"
    df_abl.to_csv(abl_csv, index=False, encoding="utf-8-sig")

    print("\n--- ABLATION COMPARISON TABLE ---")
    print(df_abl.to_string(index=False))

    return df


if __name__ == "__main__":
    run_t10_full_benchmark()
