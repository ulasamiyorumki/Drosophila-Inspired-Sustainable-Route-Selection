"""
Batch Evaluation Pipeline (SW4 & SW8)
Drosophila-Inspired Sustainable Route Selection Project

Executes the comparison pipeline across candidate route scenarios:
- Baselines: B1 (Shortest), B2 (Fastest), B3 (Lowest-CO2), B4 (Random), B5 (Geometric Heading)
- Comparison SNN: M0 (Weighted-Cost LIF/WTA)
- Primary Bio-Inspired Model: M1 (CX Steering SNN: E-PG/FC2 -> PFL3)

Calculates all core evaluation metrics:
- Distance D, Duration T, Mean Speed V, Estimated CO2
- Detour ratio I = D / D_straight
- Optimality ratios O_D, O_T, O_CO2
- Agreement flags with B1, B2, B3, B5
- M1 steering effort and correlation with detour ratio
- Seed consistency K across noise seeds
"""

import os
import sys
import argparse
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


# Default Curated Benchmark Scenarios (IE3) - 25 Origin-Destination Pairs
# Covers varied distances (short, medium, long), geometries, and topological route alternatives
DEFAULT_BENCHMARK_PAIRS = [
    {"scenario_id": "S01", "origin": "Kadıköy, İstanbul", "destination": "Beşiktaş, İstanbul", "notes": "Urban cross-strait transit"},
    {"scenario_id": "S02", "origin": "Üsküdar, İstanbul", "destination": "Sarıyer, İstanbul", "notes": "Bosphorus north-south arterial"},
    {"scenario_id": "S03", "origin": "Bakırköy, İstanbul", "destination": "Pendik, İstanbul", "notes": "Long cross-city coastal/motorway"},
    {"scenario_id": "S04", "origin": "Kızılay, Ankara", "destination": "Çayyolu, Ankara", "notes": "Radial urban corridor"},
    {"scenario_id": "S05", "origin": "Alsancak, İzmir", "destination": "Bornova, İzmir", "notes": "City center to university"},
    {"scenario_id": "S06", "origin": "Konak, İzmir", "destination": "Karşıyaka, İzmir", "notes": "Gulf loop alternative"},
    {"scenario_id": "S07", "origin": "Bursa Merkez, Bursa", "destination": "Mudanya, Bursa", "notes": "Inland to coastal port"},
    {"scenario_id": "S08", "origin": "Eskişehir Gar, Eskişehir", "destination": "Anadolu Üniversitesi, Eskişehir", "notes": "Short urban test"},
    {"scenario_id": "S09", "origin": "Antalya Kaleiçi, Antalya", "destination": "Lara, Antalya", "notes": "Coastal tourism arterial"},
    {"scenario_id": "S10", "origin": "Trabzon Meydan, Trabzon", "destination": "Akçaabat, Trabzon", "notes": "Black Sea linear coastline"},
    {"scenario_id": "S11", "origin": "Beylikdüzü, İstanbul", "destination": "Taksim, İstanbul", "notes": "Long western arterial vs motorway"},
    {"scenario_id": "S12", "origin": "Şişli, İstanbul", "destination": "Kartal, İstanbul", "notes": "Bridge transit vs ring motorway"},
    {"scenario_id": "S13", "origin": "Maltepe, İstanbul", "destination": "Ataşehir, İstanbul", "notes": "Suburban inter-district"},
    {"scenario_id": "S14", "origin": "Çankaya, Ankara", "destination": "Gölbaşı, Ankara", "notes": "Southern exit corridor"},
    {"scenario_id": "S15", "origin": "Nilüfer, Bursa", "destination": "Yıldırım, Bursa", "notes": "Bursa east-west traverse"},
    {"scenario_id": "S16", "origin": "İstanbul Havalimanı, İstanbul", "destination": "Kadıköy, İstanbul", "notes": "Airport highway vs arterial"},
    {"scenario_id": "S17", "origin": "Gebze, Kocaeli", "destination": "Levent, İstanbul", "notes": "Industrial corridor to business district"},
    {"scenario_id": "S18", "origin": "Sabiha Gökçen Havalimanı, İstanbul", "destination": "Taksim, İstanbul", "notes": "Airport cross-continental transit"},
    {"scenario_id": "S19", "origin": "Keçiören, Ankara", "destination": "Bilkent, Ankara", "notes": "North-south capital traverse"},
    {"scenario_id": "S20", "origin": "Balçova, İzmir", "destination": "Çiğli, İzmir", "notes": "Izmir bay crossing/perimeter"},
    {"scenario_id": "S21", "origin": "Avcılar, İstanbul", "destination": "Başakşehir, İstanbul", "notes": "Western suburban transit"},
    {"scenario_id": "S22", "origin": "Muratpaşa, Antalya", "destination": "Konyaaltı, Antalya", "notes": "Antalya west-east traverse"},
    {"scenario_id": "S23", "origin": "Kayseri Meydan, Kayseri", "destination": "Talas, Kayseri", "notes": "Urban to suburban hill corridor"},
    {"scenario_id": "S24", "origin": "Gaziantep Kalesi, Gaziantep", "destination": "İbrahimli, Gaziantep", "notes": "Historic core to modern district"},
    {"scenario_id": "S25", "origin": "Samsun Cumhuriyet Meydanı, Samsun", "destination": "Atakum, Samsun", "notes": "Black Sea urban/coastal route"}
]


def run_benchmark(
    pairs: list,
    output_dir: str = "benchmark_results",
    target_alternatives: int = 3,
    m1_seed: int = 42,
    num_seeds: int = 10
) -> pd.DataFrame:
    """Execute benchmark across origin-destination pairs."""
    client = OpenRouteServiceClient()
    out_path = Path(__file__).resolve().parent / output_dir
    out_path.mkdir(parents=True, exist_ok=True)

    timestamp_str = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
    all_summaries = []
    consistency_records = []
    pooled_candidate_records = []
    co2_differ_from_shortest_count = 0

    print(f"\n=======================================================")
    print(f"Starting Benchmark Suite: {len(pairs)} scenarios")
    print(f"Timestamp: {timestamp_str} UTC")
    print(f"=======================================================\n")

    for idx, item in enumerate(pairs):
        sid = item.get("scenario_id", f"S{idx+1:02d}")
        orig = item["origin"]
        dest = item["destination"]
        note = item.get("notes", "")

        print(f"[{idx+1}/{len(pairs)}] Scenario {sid}: {orig} -> {dest} ({note})...")
        try:
            routes = client.get_alternative_routes(
                start=orig,
                end=dest,
                target_alternatives=target_alternatives
            )

            if len(routes) < 2:
                print(f"  Warning: Only {len(routes)} route returned. Skipping multi-alternative comparison.")
                continue

            # Compare all 7 methods
            res = compare_all_methods(routes, m1_seed=m1_seed, scenario_id=sid)
            df_scene = res["summary_table"]
            all_summaries.append(df_scene)

            # Record all candidates for pooled correlation
            m1_eval = res["m1_result"]
            all_efforts = m1_eval["all_scores"]
            for r in routes:
                rid = r["route_id"]
                d_straight = haversine_distance_km(r.get("origin_coords", [0, 0]), r.get("destination_coords", [0, 0]))
                detour = round(r["distance_km"] / d_straight, 3) if d_straight > 0 else 1.0
                effort = all_efforts.get(rid, 0.0)
                pooled_candidate_records.append({
                    "scenario_id": sid,
                    "route_id": rid,
                    "distance_km": r["distance_km"],
                    "duration_min": r["duration_min"],
                    "estimated_co2_kg": r["estimated_co2_kg"],
                    "detour_ratio": detour,
                    "m1_effort": effort
                })

            # Acceptance test check: Lowest CO2 vs Shortest
            b1_choice = res["b1_result"]["selected_route_id"]
            b2_choice = res["b2_result"]["selected_route_id"]
            b3_choice = res["b3_result"]["selected_route_id"]
            b5_choice = res["b5_result"]["selected_route_id"]
            m1_choice = res["m1_result"]["selected_route_id"]

            if b1_choice != b3_choice:
                co2_differ_from_shortest_count += 1

            # Measure M1 seed consistency with noise std = 0.10 (meaningful noise level)
            c_res = evaluate_seed_consistency(routes, seeds=list(range(1, num_seeds + 1)))
            consistency_records.append({
                "Scenario ID": sid,
                "Origin": orig,
                "Destination": dest,
                "Alternatives Count": len(routes),
                "Dominant Route": c_res["dominant_route"],
                "Consistency K": c_res["consistency_rate_K"],
                "Counts": str(c_res["selection_counts"])
            })

            # Print brief summary of choices
            print(f"  -> Choices: M1={m1_choice} | B1(Dist)={b1_choice} | B2(Time)={b2_choice} | B3(CO2)={b3_choice} | B5(Geom)={b5_choice}")

        except Exception as e:
            print(f"  -> Error executing scenario {sid}: {e}")

    if not all_summaries:
        print("No scenario results collected.")
        return pd.DataFrame()

    final_df = pd.concat(all_summaries, ignore_index=True)
    csv_file = out_path / f"benchmark_summary_{timestamp_str}.csv"
    final_df.to_csv(csv_file, index=False, encoding="utf-8-sig")

    cons_df = pd.DataFrame(consistency_records)
    cons_file = out_path / f"seed_consistency_{timestamp_str}.csv"
    cons_df.to_csv(cons_file, index=False, encoding="utf-8-sig")

    pooled_df = pd.DataFrame(pooled_candidate_records)
    pooled_file = out_path / f"pooled_candidates_{timestamp_str}.csv"
    pooled_df.to_csv(pooled_file, index=False, encoding="utf-8-sig")

    print(f"\n=======================================================")
    print(f"BENCHMARK COMPLETED SUCCESSFULLY!")
    print(f"Summary table saved to: {csv_file}")
    print(f"Consistency table saved to: {cons_file}")
    print(f"Pooled candidates saved to: {pooled_file}")
    print(f"=======================================================\n")

    # High-level statistics
    m1_rows = final_df[final_df["Method ID"] == "M1"]
    if not m1_rows.empty:
        n_scenarios = len(m1_rows)
        agree_b1 = (m1_rows["Agrees with Shortest (B1)"] == "Yes").sum()
        agree_b2 = (m1_rows["Agrees with Fastest (B2)"] == "Yes").sum()
        agree_b3 = (m1_rows["Agrees with Min-CO2 (B3)"] == "Yes").sum()
        agree_b5 = (m1_rows["Agrees with Geometric (B5)"] == "Yes").sum()

        print(f"=== Objective Results Summary ({n_scenarios} scenarios evaluated) ===")
        print(f"• CO2 Acceptance Test: Lowest-CO2 != Shortest in {co2_differ_from_shortest_count}/{n_scenarios} scenarios ({co2_differ_from_shortest_count/n_scenarios*100:.1f}%)")
        print(f"• M1 Agreement with Geometric Rule (B5):      {agree_b5}/{n_scenarios} ({agree_b5/n_scenarios*100:.1f}%)")
        print(f"• M1 Agreement with Shortest Path (B1):       {agree_b1}/{n_scenarios} ({agree_b1/n_scenarios*100:.1f}%)")
        print(f"• M1 Agreement with Fastest Path (B2):        {agree_b2}/{n_scenarios} ({agree_b2/n_scenarios*100:.1f}%)")
        print(f"• M1 Agreement with Lowest-CO2 Route (B3):    {agree_b3}/{n_scenarios} ({agree_b3/n_scenarios*100:.1f}%)")

        # Pooled Pearson Correlation between M1 Effort and Detour Ratio across ALL candidate routes
        if len(pooled_df) > 2:
            efforts_all = pooled_df["m1_effort"].astype(float)
            detours_all = pooled_df["detour_ratio"].astype(float)
            if np.std(efforts_all) > 0 and np.std(detours_all) > 0:
                corr_pooled = np.corrcoef(efforts_all, detours_all)[0, 1]
                print(f"• Pooled Pearson Correlation (M1 Effort vs Detour Ratio on all {len(pooled_df)} routes): r = {corr_pooled:.3f}")

    return final_df


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Run Drosophila route selection benchmark")
    parser.add_argument("--limit", type=int, default=5, help="Number of scenarios to run (default: 5)")
    args = parser.parse_args()

    selected_pairs = DEFAULT_BENCHMARK_PAIRS[:args.limit]
    run_benchmark(selected_pairs)
