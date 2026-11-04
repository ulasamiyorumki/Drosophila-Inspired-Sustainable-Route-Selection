"""
Snapshot Benchmark Runner for Drosophila CX Route Selection
Executes 33 distinct multi-alternative scenarios across Turkey.
Produces comprehensive benchmark tables with zero network dependence.
"""

import os
import sys
import glob
import json
from datetime import datetime, timezone
from pathlib import Path
import pandas as pd
import numpy as np

# Ensure Source is on sys.path
_repo_root = Path(__file__).resolve().parent.parent
if str(_repo_root) not in sys.path:
    sys.path.insert(0, str(_repo_root))

from Source.API.openrouterservice import OpenRouteServiceClient
from Source.Evaluation.metrics import (
    compare_all_methods,
    evaluate_seed_consistency,
    haversine_distance_km
)


def load_all_snapshot_scenarios(snapshots_dir: Path) -> list:
    """Load and deduplicate all distinct multi-alternative scenarios from disk snapshots."""
    client = OpenRouteServiceClient()
    scenarios = []
    seen_keys = set()

    for path in sorted(glob.glob(str(snapshots_dir / "*.json"))):
        with open(path) as f:
            d = json.load(f)
        meta = d.get("_metadata", {})
        coords = meta.get("coordinates")
        if not coords or len(coords) != 2:
            continue
        key = (round(coords[0][0], 3), round(coords[0][1], 3), round(coords[1][0], 3), round(coords[1][1], 3))
        if key in seen_keys:
            continue
        routes = client.parse_routes(d)
        distinct = []
        for r in routes:
            is_dup = False
            for ex in distinct:
                d_base = max(1e-3, min(r["distance_km"], existing["distance_km"] if "existing" in locals() else ex["distance_km"]))
                t_base = max(1e-3, min(r["duration_min"], existing["duration_min"] if "existing" in locals() else ex["duration_min"]))
                d_rel = abs(r["distance_km"] - ex["distance_km"]) / d_base
                t_rel = abs(r["duration_min"] - ex["duration_min"]) / t_base
                if d_rel < 0.01 and t_rel < 0.01:
                    is_dup = True
                    break
            if not is_dup:
                distinct.append(r)
        if len(distinct) >= 2:
            seen_keys.add(key)
            for idx, r in enumerate(distinct):
                r["route_id"] = f"R{idx+1}"
            o_name = routes[0].get("origin_name", f"{coords[0][1]:.3f},{coords[0][0]:.3f}")
            d_name = routes[0].get("destination_name", f"{coords[1][1]:.3f},{coords[1][0]:.3f}")
            scenarios.append({
                "scenario_id": f"S{len(scenarios)+1:02d}",
                "origin": o_name,
                "destination": d_name,
                "routes": distinct,
                "coords": coords,
                "snapshot_file": Path(path).name
            })
    return scenarios


def run_full_evaluation(output_dir: str = "benchmark_results", m1_seed: int = 42, num_seeds: int = 10):
    repo_source = Path(__file__).resolve().parent
    snapshots_dir = repo_source / "API" / "snapshots"
    out_path = repo_source / output_dir
    out_path.mkdir(parents=True, exist_ok=True)

    scenarios = load_all_snapshot_scenarios(snapshots_dir)
    print(f"Loaded {len(scenarios)} verified multi-alternative scenarios.")

    timestamp_str = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
    all_summaries = []
    consistency_records = []
    pooled_candidate_records = []
    within_scenario_records = []

    for sc in scenarios:
        sid = sc["scenario_id"]
        orig = sc["origin"]
        dest = sc["destination"]
        routes = sc["routes"]

        # Run comparison across all methods
        res = compare_all_methods(routes, m1_seed=m1_seed, scenario_id=sid)
        df_scene = res["summary_table"]
        all_summaries.append(df_scene)

        m1_eval = res["m1_result"]
        m1_pfl2_eval = res["m1_pfl2_result"]

        scene_efforts_base = []
        scene_efforts_pfl2 = []
        scene_detours = []

        for r in routes:
            rid = r["route_id"]
            d_straight = haversine_distance_km(r.get("origin_coords", [0, 0]), r.get("destination_coords", [0, 0]))
            detour = round(r["distance_km"] / d_straight, 3) if d_straight > 0 else 1.0

            ev_base = m1_eval["all_scores"].get(rid, 0.0)
            ev_pfl2 = m1_pfl2_eval["all_scores"].get(rid, 0.0)
            back_ratio = m1_eval.get("all_backward_ratios", {}).get(rid, 0.0)

            scene_efforts_base.append(ev_base)
            scene_efforts_pfl2.append(ev_pfl2)
            scene_detours.append(detour)

            pooled_candidate_records.append({
                "scenario_id": sid,
                "route_id": rid,
                "distance_km": r["distance_km"],
                "duration_min": r["duration_min"],
                "estimated_co2_kg": r["estimated_co2_kg"],
                "detour_ratio": detour,
                "m1_effort_base": ev_base,
                "m1_effort_pfl2": ev_pfl2,
                "backward_time_ratio": back_ratio
            })

        # Within-scenario correlation
        r_scene_base = np.nan
        r_scene_pfl2 = np.nan
        if len(routes) >= 2 and np.std(scene_detours) > 1e-5:
            if np.std(scene_efforts_base) > 1e-5:
                r_scene_base = round(float(np.corrcoef(scene_detours, scene_efforts_base)[0, 1]), 4)
            if np.std(scene_efforts_pfl2) > 1e-5:
                r_scene_pfl2 = round(float(np.corrcoef(scene_detours, scene_efforts_pfl2)[0, 1]), 4)

        within_scenario_records.append({
            "scenario_id": sid,
            "origin": orig,
            "destination": dest,
            "num_routes": len(routes),
            "r_detour_effort_base": r_scene_base,
            "r_detour_effort_pfl2": r_scene_pfl2
        })

        # Consistency K under meaningful noise (sigma = 0.10)
        c_res = evaluate_seed_consistency(routes, seeds=list(range(1, num_seeds + 1)), noise_std=0.10)
        consistency_records.append({
            "Scenario ID": sid,
            "Origin": orig,
            "Destination": dest,
            "Alternatives Count": len(routes),
            "Dominant Route": c_res["dominant_route"],
            "Consistency K": c_res["consistency_rate_K"],
            "Counts": str(c_res["selection_counts"])
        })

    final_df = pd.concat(all_summaries, ignore_index=True)
    csv_file = out_path / f"benchmark_summary_{timestamp_str}.csv"
    final_df.to_csv(csv_file, index=False, encoding="utf-8-sig")

    cons_df = pd.DataFrame(consistency_records)
    cons_file = out_path / f"seed_consistency_{timestamp_str}.csv"
    cons_df.to_csv(cons_file, index=False, encoding="utf-8-sig")

    pooled_df = pd.DataFrame(pooled_candidate_records)
    pooled_file = out_path / f"pooled_candidates_{timestamp_str}.csv"
    pooled_df.to_csv(pooled_file, index=False, encoding="utf-8-sig")

    within_df = pd.DataFrame(within_scenario_records)
    within_file = out_path / f"within_scenario_correlations_{timestamp_str}.csv"
    within_df.to_csv(within_file, index=False, encoding="utf-8-sig")

    # Trade-off Analysis (B1 vs B2 vs B3)
    pivot = final_df.pivot(index="Scenario ID", columns="Method ID", values="Selected Route ID")
    is_tradeoff = (pivot["B1"] != pivot["B2"]) | (pivot["B1"] != pivot["B3"]) | (pivot["B2"] != pivot["B3"])

    tradeoff_ids = pivot[is_tradeoff].index.tolist()
    no_tradeoff_ids = pivot[~is_tradeoff].index.tolist()

    analysis_rows = []
    for grp_name, grp_ids in [
        ("All Scenarios", pivot.index.tolist()),
        ("Trade-off Scenarios (Informative: Shortest != Fastest/CO2)", tradeoff_ids),
        ("No-Trade-off Scenarios (Redundant: Shortest == Fastest == CO2)", no_tradeoff_ids)
    ]:
        if not grp_ids:
            continue
        sub = pivot.loc[grp_ids]
        n_grp = len(sub)
        analysis_rows.append({
            "Group": grp_name,
            "Count": n_grp,
            "M1 vs B5 (Geometric)": f"{(sub['M1'] == sub['B5']).sum()}/{n_grp} ({(sub['M1'] == sub['B5']).mean()*100:.1f}%)",
            "M1 vs B1 (Shortest)": f"{(sub['M1'] == sub['B1']).sum()}/{n_grp} ({(sub['M1'] == sub['B1']).mean()*100:.1f}%)",
            "M1 vs B2 (Fastest)": f"{(sub['M1'] == sub['B2']).sum()}/{n_grp} ({(sub['M1'] == sub['B2']).mean()*100:.1f}%)",
            "M1 vs B3 (Lowest CO2)": f"{(sub['M1'] == sub['B3']).sum()}/{n_grp} ({(sub['M1'] == sub['B3']).mean()*100:.1f}%)",
            "M1_PFL2 vs B1 (Shortest)": f"{(sub['M1_PFL2'] == sub['B1']).sum()}/{n_grp} ({(sub['M1_PFL2'] == sub['B1']).mean()*100:.1f}%)",
            "M1_PFL2 vs B2 (Fastest)": f"{(sub['M1_PFL2'] == sub['B2']).sum()}/{n_grp} ({(sub['M1_PFL2'] == sub['B2']).mean()*100:.1f}%)",
            "M1_PFL2 vs B5 (Geometric)": f"{(sub['M1_PFL2'] == sub['B5']).sum()}/{n_grp} ({(sub['M1_PFL2'] == sub['B5']).mean()*100:.1f}%)",
            "M1 vs M1_PFL2 (Agreement)": f"{(sub['M1'] == sub['M1_PFL2']).sum()}/{n_grp} ({(sub['M1'] == sub['M1_PFL2']).mean()*100:.1f}%)"
        })

    tradeoff_df = pd.DataFrame(analysis_rows)
    tradeoff_file = out_path / f"tradeoff_analysis_{timestamp_str}.csv"
    tradeoff_df.to_csv(tradeoff_file, index=False, encoding="utf-8-sig")

    print(f"\nEvaluation of {len(scenarios)} scenarios completed successfully!")
    print(f"Summary: {csv_file.name}")
    print(f"Tradeoff: {tradeoff_file.name}")
    print(f"Correlations: {within_file.name}")
    print(f"Consistency: {cons_file.name}")

    return {
        "timestamp": timestamp_str,
        "csv_file": csv_file,
        "tradeoff_file": tradeoff_file,
        "within_file": within_file,
        "cons_file": cons_file,
        "pooled_file": pooled_file
    }


if __name__ == "__main__":
    run_full_evaluation()
