"""Export one genuine saved ORS response to the dashboard contract."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
# The offline snapshot exporter must never load a local .env file.
os.environ["PYTHON_DOTENV_DISABLED"] = "1"

from Source.API.openrouterservice import OpenRouteServiceClient  # noqa: E402
from Source.Evaluation.baselines import agreement, baseline_choices  # noqa: E402
from Source.Export.spike_capture import evaluate_with_spikes  # noqa: E402
from Source.Model.m2_nine_class_snn import CLASS_ORDER, EightClassDecisionPathSNN, MODEL_LABEL  # noqa: E402


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def export_snapshot(snapshot_path: Path, output_path: Path, scenario_id: str, include_all_route_spikes: bool = False) -> dict[str, Any]:
    raw = json.loads(snapshot_path.read_text(encoding="utf-8"))
    client = OpenRouteServiceClient(api_key="", snapshot_dir=snapshot_path.parent)
    routes = client.parse_routes(raw, origin_name="ORS snapshot", destination_name="ORS snapshot")
    if not routes:
        raise ValueError(f"No route features in {snapshot_path}")
    for route in routes:
        route["scenario_id"] = scenario_id
    model = EightClassDecisionPathSNN()
    selected_id, scores = model.select_route(routes)
    if selected_id is None:
        raise ValueError("M2 did not return a route selection")

    scores_with_ids = sorted(((float(score), route_id) for route_id, score in scores.items()), key=lambda item: (item[0], item[1]))
    best_score = scores_with_ids[0][0]
    second_score = scores_with_ids[1][0] if len(scores_with_ids) > 1 else None
    margin = None if second_score is None else (0.0 if second_score == 0 and best_score == 0 else 100.0 * (second_score - best_score) / max(abs(second_score), 1e-12))
    tied = margin is not None and margin <= 2.0
    baselines = baseline_choices(routes, seed=42)
    model_file = ROOT / "Source/Model/m2_nine_class_snn.py"
    param_file = ROOT / "Source/Model/config/m2_nine_class_snn_assumptions.json"
    selected_route = next(route for route in routes if route["route_id"] == selected_id)

    exported_routes = []
    all_spikes = {}
    for route in routes:
        score = float(scores[route["route_id"]])
        exported_routes.append({
            "route_id": route["route_id"], "distance_km": route["distance_km"],
            "duration_min": route["duration_min"], "co2_kg_estimate": route["estimated_co2_kg"],
            "co2_method": route["co2_model"], "geometry": route["geometry_coords"],
            "steps": [{"idx": int(s.get("step_index", i)), "distance_km": s.get("distance_km", 0),
                       "duration_min": s.get("duration_min", 0), "mean_speed_kmh": s.get("speed_kmh", 0),
                       "bearing_deg": s.get("heading_deg", 0),
                       "turn_deg": ((float(s.get("heading_deg", 0)) - (float(route["steps"][max(i-1, 0)].get("heading_deg", 0)))) + 180) % 360 - 180,
                       "goal_bearing_deg": s.get("goal_bearing_deg", 0), "way_points": s.get("way_points", [0, 0])}
                      for i, s in enumerate(route["steps"])],
            "model_score": score, "selected_by_model": route["route_id"] == selected_id,
        })
        if include_all_route_spikes or route["route_id"] == selected_id:
            spike_model = EightClassDecisionPathSNN()
            result, raster = evaluate_with_spikes(spike_model, route)
            if result["score"] != score:
                raise AssertionError(f"Spike wrapper changed {route['route_id']} score: {result['score']} != {score}")
            all_spikes[route["route_id"]] = raster

    def excess(field: str) -> float | None:
        values = [float(r[field]) for r in exported_routes]
        minimum = min(values)
        if minimum == 0:
            return None
        chosen = next(r for r in exported_routes if r["route_id"] == selected_id)
        return round((float(chosen[field]) - minimum) / minimum * 100.0, 6)

    scenario = {
        "schema_version": "0.1", "scenario_id": scenario_id,
        "retrieved_at": raw.get("_metadata", {}).get("retrieved_at", raw.get("retrieved_at")),
        "data_source": "OpenRouteService (OpenStreetMap)", "label": "exploratory",
        "model": {"name": "M2-v2", "description": "M2-v2: an exploratory, deterministic LIF spiking prototype with nine named neuron-class populations: E-PG, P-EN, Δ7, FC2, hΔB, PFL3, PFL2, DNa02, DNa03. The decision path has eight classes. hΔB is simulated and recorded in parallel but is not part of the decision score. Per ORS route step the network runs 24 time steps x 5 ms = 120 ms. The route score is the duration-weighted mean of the step outputs; the route with the lowest score is selected. If the best two scores are within 2 %, the result is flagged as a tie (the code picks by route id, which is not a meaningful preference). Distance and CO2 do not enter the score. They are evaluation metrics only. The model is not biologically validated and its results so far are exploratory (development scenarios, no independent test set yet).",
                  "code_hash": sha256(model_file), "param_hash": sha256(param_file),
                  "decision_path_classes": 8, "recorded_only": ["hDeltaB"]},
        "routes": exported_routes,
        "selection": {"model_route_id": selected_id, "tie_within_2pct": tied,
                      "margin_pct_to_second": None if margin is None else round(margin, 6),
                      "tie_note": "difference within 2% — not a reliable preference" if tied else None,
                      "tie_break": "route_id" if tied else None},
        "baselines": {"B1_shortest": baselines["B1"], "B2_fastest": baselines["B2"],
                      "B3_lowest_co2_estimate": baselines["B3"],
                      "B4_random_seeded": {"seed": 42, "route_id": baselines["B4"]},
                      "B5_geometric_heading_error": baselines["B5"]},
        "agreement": agreement(selected_id, baselines),
        "excess_vs_best_pct": {"distance": excess("distance_km"), "duration": excess("duration_min"),
                               "co2_estimate": excess("co2_kg_estimate")},
        "spikes": {"step_ms": 5, "steps_per_window": 24, "classes": CLASS_ORDER,
                   "per_route": all_spikes, "capture_scope": "all routes" if include_all_route_spikes else "selected route"},
        "source_snapshot": snapshot_path.name,
        "scenario_metadata": {"coordinates_order": "[longitude, latitude]", "route_count": len(routes)},
    }
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(scenario, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return scenario


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("snapshot", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--scenario-id", required=True)
    parser.add_argument("--all-route-spikes", action="store_true")
    args = parser.parse_args()
    scenario = export_snapshot(args.snapshot, args.output, args.scenario_id, args.all_route_spikes)
    print(f"Wrote {args.output}: {len(scenario['routes'])} routes, selected {scenario['selection']['model_route_id']}")


if __name__ == "__main__":
    main()
