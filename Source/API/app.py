"""Read-only local API for saved route scenario JSON and SQLite run history."""
from __future__ import annotations

import json
import sqlite3
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

ROOT = Path(__file__).resolve().parents[2]
SCENARIOS = ROOT / "docs/dashboard/examples"
DATABASE = ROOT / "Source/Database/route_selection.sqlite3"

app = FastAPI(title="Drosophila route visualization API", version="0.1.0")
app.add_middleware(CORSMiddleware, allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
                   allow_credentials=False, allow_methods=["GET"], allow_headers=["*"])


@app.get("/health")
def health():
    return {"status": "ok", "mode": "saved data only"}


@app.get("/scenarios")
def scenarios():
    items = []
    for path in sorted(SCENARIOS.glob("*.json")):
        data = json.loads(path.read_text(encoding="utf-8"))
        items.append({"scenario_id": data["scenario_id"], "retrieved_at": data.get("retrieved_at"),
                      "route_count": len(data.get("routes", [])), "file": path.name})
    return items


@app.get("/scenarios/{scenario_id}")
def scenario(scenario_id: str):
    for path in SCENARIOS.glob("*.json"):
        data = json.loads(path.read_text(encoding="utf-8"))
        if data.get("scenario_id") == scenario_id:
            return data
    raise HTTPException(status_code=404, detail="Scenario not found")


@app.get("/history")
def history(limit: int = 100):
    if not DATABASE.exists():
        return []
    limit = max(1, min(limit, 500))
    uri = f"file:{DATABASE.as_posix()}?mode=ro"
    try:
        with sqlite3.connect(uri, uri=True) as db:
            db.row_factory = sqlite3.Row
            rows = db.execute("SELECT run_id, started_at, finished_at, run_type, model_name, status, "
                              "scenario_ids_json, candidate_count, selected_route_id FROM test_runs "
                              "ORDER BY started_at DESC LIMIT ?", (limit,)).fetchall()
        result = []
        for row in rows:
            item = dict(row)
            item["scenario_ids"] = json.loads(item.pop("scenario_ids_json") or "[]")
            result.append(item)
        return result
    except sqlite3.Error as exc:
        raise HTTPException(status_code=503, detail="Saved history is unavailable") from exc
