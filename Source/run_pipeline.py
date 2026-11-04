"""
Batch Evaluation Pipeline (SW4, SW8 & Trade-off Analysis)
Drosophila-Inspired Sustainable Route Selection Project

Executes the comparison pipeline across candidate route scenarios:
- Baselines: B1 (Shortest), B2 (Fastest), B3 (Lowest-CO2), B4 (Random), B5 (Geometric Heading)
- Comparison SNN: M0 (Weighted-Cost LIF/WTA)
- Primary Bio-Inspired Models:
    - M1 (CX Steering SNN: E-PG/FC2 -> PFL3 pure steering error)
    - M1_PFL2 (CX Steering SNN: PFL3 + PFL2 anti-goal compensation to resolve false nulling)

Calculates all core evaluation metrics:
- Distance D, Duration T, Mean Speed V, Estimated CO2
- Detour ratio I = D / D_straight
- Optimality ratios O_D, O_T, O_CO2
- Agreement flags with B1, B2, B3, B5
- Backward time ratio (% duration with heading error > 90 deg)
- Within-scenario correlation r(detour, effort) per scenario
- Seed consistency K across noise seeds (sigma = 0.10)
- Trade-off vs No-Trade-off scenario stratification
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


# Curated Benchmark Scenarios (IE3) - 38 Origin-Destination Pairs across Turkey
DEFAULT_BENCHMARK_PAIRS = [
    # Istanbul Corridors (<50 km, varied bridges, tunnels, coastal arterials, ring motorways)
    {"scenario_id": "S01", "origin": "Kadıköy, İstanbul", "destination": "Beşiktaş, İstanbul", "notes": "Cross-strait bridge vs tunnel corridor"},
    {"scenario_id": "S02", "origin": "Üsküdar, İstanbul", "destination": "Sarıyer, İstanbul", "notes": "Bosphorus coastal road vs TEM ring"},
    {"scenario_id": "S03", "origin": "Bakırköy, İstanbul", "destination": "Pendik, İstanbul", "notes": "Coastal Kennedy Ave vs D-100 vs TEM"},
    {"scenario_id": "S04", "origin": "Beylikdüzü, İstanbul", "destination": "Taksim, İstanbul", "notes": "D-100 western arterial vs TEM motorway"},
    {"scenario_id": "S05", "origin": "Şişli, İstanbul", "destination": "Kartal, İstanbul", "notes": "15 July Martyrs Bridge vs FSM Bridge"},
    {"scenario_id": "S06", "origin": "Maltepe, İstanbul", "destination": "Ataşehir, İstanbul", "notes": "Suburban inter-district alternatives"},
    {"scenario_id": "S07", "origin": "Sabiha Gökçen Havalimanı, İstanbul", "destination": "Taksim, İstanbul", "notes": "Airport cross-continental transit"},
    {"scenario_id": "S08", "origin": "Avcılar, İstanbul", "destination": "Başakşehir, İstanbul", "notes": "Western suburban arterial vs highway"},
    {"scenario_id": "S09", "origin": "Tuzla, İstanbul", "destination": "Levent, İstanbul", "notes": "Industrial rim to central business district"},
    {"scenario_id": "S10", "origin": "Kadıköy, İstanbul", "destination": "Eyüpsultan, İstanbul", "notes": "Golden Horn perimeter vs tunnel"},
    {"scenario_id": "S11", "origin": "Pendik, İstanbul", "destination": "Ümraniye, İstanbul", "notes": "Asian side north-south traverse"},
    {"scenario_id": "S12", "origin": "Fatih, İstanbul", "destination": "Sarıyer, İstanbul", "notes": "Coastal Buyukdere vs inner highway"},
    {"scenario_id": "S13", "origin": "Bakırköy, İstanbul", "destination": "Levent, İstanbul", "notes": "E-5 vs Basin Ekspres vs TEM"},
    {"scenario_id": "S14", "origin": "Zeytinburnu, İstanbul", "destination": "Ataşehir, İstanbul", "notes": "Bosphorus crossing arterial alternatives"},

    # Ankara Corridors (Radial arteries, Eskişehir road, Konya road, Ring)
    {"scenario_id": "S15", "origin": "Kızılay, Ankara", "destination": "Çayyolu, Ankara", "notes": "Radial urban corridor (Eskişehir Road)"},
    {"scenario_id": "S16", "origin": "Keçiören, Ankara", "destination": "Bilkent, Ankara", "notes": "North-south capital traverse"},
    {"scenario_id": "S17", "origin": "Çankaya, Ankara", "destination": "Gölbaşı, Ankara", "notes": "Southern exit corridor (Konya road vs bypass)"},
    {"scenario_id": "S18", "origin": "Batıkent, Ankara", "destination": "Kızılay, Ankara", "notes": "Northwestern corridor vs Istanbul road"},
    {"scenario_id": "S19", "origin": "Etimesgut, Ankara", "destination": "Mamak, Ankara", "notes": "East-west capital crossing via ring vs center"},
    {"scenario_id": "S20", "origin": "Yenimahalle, Ankara", "destination": "ODTÜ, Ankara", "notes": "Anadolu Boulevard vs inner avenues"},
    {"scenario_id": "S21", "origin": "Keçiören, Ankara", "destination": "Çankaya, Ankara", "notes": "Central urban arterial vs ring road"},

    # Izmir Aegean Corridors (Gulf perimeter, highway bypass, coastal)
    {"scenario_id": "S22", "origin": "Alsancak, İzmir", "destination": "Bornova, İzmir", "notes": "City center to university (Altınyol vs Ankara Cad)"},
    {"scenario_id": "S23", "origin": "Konak, İzmir", "destination": "Karşıyaka, İzmir", "notes": "Gulf perimeter vs inner beltway"},
    {"scenario_id": "S24", "origin": "Balçova, İzmir", "destination": "Çiğli, İzmir", "notes": "Izmir bay inner ring vs motorway perimeter"},
    {"scenario_id": "S25", "origin": "Buca, İzmir", "destination": "Bornova, İzmir", "notes": "O-30 ring highway vs inner arterial"},
    {"scenario_id": "S26", "origin": "Karşıyaka, İzmir", "destination": "Bornova, İzmir", "notes": "Coastal Anadolu Cad vs ring motorway"},
    {"scenario_id": "S27", "origin": "Gaziemir, İzmir", "destination": "Konak, İzmir", "notes": "Airport highway corridor vs Yeşillik Cad"},

    # Bursa Inland Corridors (<30 km)
    {"scenario_id": "S28", "origin": "Nilüfer, Bursa", "destination": "Yıldırım, Bursa", "notes": "Bursa central east-west traverse"},
    {"scenario_id": "S29", "origin": "Osmangazi, Bursa", "destination": "Görükle, Bursa", "notes": "Izmir highway corridor vs inner boulevard"},
    {"scenario_id": "S30", "origin": "Mudanya İskelesi, Bursa", "destination": "Nilüfer, Bursa", "notes": "Coastal port to university district"},

    # Antalya Mediterranean Corridors
    {"scenario_id": "S31", "origin": "Antalya Kaleiçi, Antalya", "destination": "Lara, Antalya", "notes": "Coastal tourism arterial vs Aspendos blvd"},
    {"scenario_id": "S32", "origin": "Muratpaşa, Antalya", "destination": "Konyaaltı, Antalya", "notes": "Antalya west-east traverse"},
    {"scenario_id": "S33", "origin": "Kepez, Antalya", "destination": "Lara, Antalya", "notes": "Northern ring vs urban core to coast"},

    # Eskişehir Central Anatolia Corridors
    {"scenario_id": "S34", "origin": "Eskişehir Gar, Eskişehir", "destination": "Anadolu Üniversitesi, Eskişehir", "notes": "Urban core to university campus"},
    {"scenario_id": "S35", "origin": "Tepebaşı, Eskişehir", "destination": "Odunpazarı, Eskişehir", "notes": "North-south historical district traverse"},

    # Adana Southern Corridors
    {"scenario_id": "S36", "origin": "Seyhan, Adana", "destination": "Çukurova, Adana", "notes": "Urban center to northern district"},
    {"scenario_id": "S37", "origin": "Yüreğir, Adana", "destination": "Seyhan, Adana", "notes": "Cross-river transit alternatives"},

    # Konya Central Anatolia Corridor
    {"scenario_id": "S38", "origin": "Selçuklu, Konya", "destination": "Meram, Konya", "notes": "University corridor vs historic center"}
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
    within_scenario_records = []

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
                target_alternatives=target_alternatives,
                share_factor=0.5
            )

            if len(routes) < 2:
                print(f"  Warning: Only {len(routes)} distinct route after deduplication. Skipping multi-alternative comparison.")
                continue

            # Compare all methods (B1-B5, M0, M1, M1_PFL2)
            res = compare_all_methods(routes, m1_seed=m1_seed, scenario_id=sid)
            df_scene = res["summary_table"]
            all_summaries.append(df_scene)

            m1_eval = res["m1_result"]
            m1_pfl2_eval = res["m1_pfl2_result"]

            # Record all candidates for pooled correlation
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

            # Within-scenario correlation (r(detour, effort))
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

            # Measure M1 seed consistency with noise std = 0.10 (meaningful noise level)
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

            # Print brief summary of choices
            b1_choice = res["b1_result"]["selected_route_id"]
            b2_choice = res["b2_result"]["selected_route_id"]
            b3_choice = res["b3_result"]["selected_route_id"]
            b5_choice = res["b5_result"]["selected_route_id"]
            m1_choice = res["m1_result"]["selected_route_id"]
            m1_pfl2_choice = res["m1_pfl2_result"]["selected_route_id"]

            has_tradeoff = not (b1_choice == b2_choice == b3_choice)
            print(f"  -> Choices: M1={m1_choice} | M1_PFL2={m1_pfl2_choice} | B1(Dist)={b1_choice} | B2(Time)={b2_choice} | B3(CO2)={b3_choice} | B5(Geom)={b5_choice} | Trade-off: {has_tradeoff}")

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

    within_df = pd.DataFrame(within_scenario_records)
    within_file = out_path / f"within_scenario_correlations_{timestamp_str}.csv"
    within_df.to_csv(within_file, index=False, encoding="utf-8-sig")

    # Trade-off vs No Trade-off Analysis
    pivot = final_df.pivot(index="Scenario ID", columns="Method ID", values="Selected Route ID")
    is_tradeoff = (pivot["B1"] != pivot["B2"]) | (pivot["B1"] != pivot["B3"]) | (pivot["B2"] != pivot["B3"])
    
    tradeoff_ids = pivot[is_tradeoff].index.tolist()
    no_tradeoff_ids = pivot[~is_tradeoff].index.tolist()

    analysis_rows = []
    for grp_name, grp_ids in [("All Scenarios", pivot.index.tolist()), ("Trade-off Scenarios (Informative)", tradeoff_ids), ("No-Trade-off Scenarios (Redundant)", no_tradeoff_ids)]:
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

    print(f"\n=======================================================")
    print(f"BENCHMARK COMPLETED SUCCESSFULLY!")
    print(f"Summary table saved to: {csv_file}")
    print(f"Consistency table saved to: {cons_file}")
    print(f"Pooled candidates saved to: {pooled_file}")
    print(f"Within-scenario correlations saved to: {within_file}")
    print(f"Tradeoff analysis saved to: {tradeoff_file}")
    print(f"=======================================================\n")

    return final_df


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Run Drosophila route selection benchmark")
    parser.add_argument("--limit", type=int, default=38, help="Number of scenarios to run (default: 38)")
    args = parser.parse_args()

    selected_pairs = DEFAULT_BENCHMARK_PAIRS[:args.limit]
    run_benchmark(selected_pairs)
