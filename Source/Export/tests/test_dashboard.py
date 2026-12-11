import json
from pathlib import Path

import jsonschema
from fastapi.testclient import TestClient

from Source.API.app import app
from Source.Export.export_scenario import export_snapshot
from Source.Export.spike_capture import evaluate_with_spikes
from Source.Model.m2_nine_class_snn import EightClassDecisionPathSNN

ROOT = Path(__file__).resolve().parents[3]
EXAMPLES = ROOT / "docs/dashboard/examples"


def test_examples_validate_and_have_real_route_data():
    schema = json.loads((ROOT / "docs/dashboard/scenario.schema.json").read_text())
    files = sorted(EXAMPLES.glob("*.json"))
    assert len(files) >= 3
    for file in files:
        data = json.loads(file.read_text())
        jsonschema.validate(data, schema)
        assert data["data_source"] == "OpenRouteService (OpenStreetMap)"
        assert data["scenario_metadata"]["route_count"] >= 1
    examples = [json.loads(file.read_text()) for file in files]
    assert len({item["scenario_id"] for item in examples}) >= 3
    assert any(len(item["routes"]) >= 3 for item in examples)
    assert any(item["selection"]["tie_within_2pct"] for item in examples)
    for item in examples:
        assert item["model"]["code_hash"] == __import__("hashlib").sha256((ROOT / "Source/Model/m2_nine_class_snn.py").read_bytes()).hexdigest()
        assert item["model"]["param_hash"] == __import__("hashlib").sha256((ROOT / "Source/Model/config/m2_nine_class_snn_assumptions.json").read_bytes()).hexdigest()


def test_export_is_deterministic(tmp_path, monkeypatch):
    from Source.Database import sqlite_store
    monkeypatch.setattr(sqlite_store, "DATABASE_PATH", tmp_path / "test_results.sqlite3")
    snapshot = ROOT / "Source/API/snapshots/ors_raw_20261128_173804_28.981_41.088_to_29.006_41.067.json"
    one = export_snapshot(snapshot, tmp_path / "one.json", "TEST_KAGITHANE")
    two = export_snapshot(snapshot, tmp_path / "two.json", "TEST_KAGITHANE")
    one.pop("retrieved_at", None)
    two.pop("retrieved_at", None)
    assert one == two
    assert (tmp_path / "one.json").read_bytes() == (tmp_path / "two.json").read_bytes()


def test_spike_capture_preserves_scores(tmp_path, monkeypatch):
    from Source.Database import sqlite_store
    monkeypatch.setattr(sqlite_store, "DATABASE_PATH", tmp_path / "test_results.sqlite3")
    sample = json.loads(next(EXAMPLES.glob("*.json")).read_text())
    routes = []
    for source in sample["routes"]:
        routes.append({"route_id": source["route_id"], "distance_km": source["distance_km"],
                       "duration_min": source["duration_min"], "duration_sec": source["duration_min"] * 60,
                       "estimated_co2_kg": source["co2_kg_estimate"],
                       "initial_heading_deg": source["steps"][0]["bearing_deg"],
                       "destination_bearing_deg": source["steps"][-1]["goal_bearing_deg"],
                       "steps": [{"heading_deg": s["bearing_deg"], "goal_bearing_deg": s["goal_bearing_deg"],
                                  "duration_sec": s["duration_min"] * 60, "distance_km": s["distance_km"]}
                                 for s in source["steps"]]})
    reference = EightClassDecisionPathSNN()
    _, reference_scores = reference.select_route(routes)
    for route in routes:
        captured_model = EightClassDecisionPathSNN()
        result, spikes = evaluate_with_spikes(captured_model, route)
        assert result["score"] == reference_scores[route["route_id"]]
        assert len(spikes) == len(route["steps"])


def test_api_saved_scenarios_and_read_only_history():
    client = TestClient(app)
    assert client.get("/health").json()["status"] == "ok"
    listing = client.get("/scenarios").json()
    assert len(listing) >= 3
    scenario_id = listing[0]["scenario_id"]
    assert client.get(f"/scenarios/{scenario_id}").status_code == 200
    assert client.get("/scenarios/not-real").status_code == 404
    assert isinstance(client.get("/history").json(), list)
