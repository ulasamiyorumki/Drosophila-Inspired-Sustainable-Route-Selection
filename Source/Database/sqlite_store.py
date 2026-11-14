"""Save every M2 route-selection run and route-level output to SQLite."""

from __future__ import annotations

import hashlib
import json
import sqlite3
import uuid
from contextlib import closing
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATABASE_PATH = Path(__file__).resolve().parent / "route_selection.sqlite3"


def _now_utc() -> str:
    return datetime.now(timezone.utc).isoformat()


def _sha256(path: Path) -> str | None:
    try:
        return hashlib.sha256(path.read_bytes()).hexdigest()
    except OSError:
        return None


def _json(value: Any) -> str:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, default=str)


def _connect() -> sqlite3.Connection:
    DATABASE_PATH.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(DATABASE_PATH, timeout=30)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    connection.execute("PRAGMA busy_timeout = 30000")
    connection.executescript(
        """
        CREATE TABLE IF NOT EXISTS test_runs (
            run_id TEXT PRIMARY KEY,
            started_at TEXT NOT NULL,
            finished_at TEXT,
            run_type TEXT NOT NULL,
            model_name TEXT NOT NULL,
            status TEXT NOT NULL,
            scenario_ids_json TEXT NOT NULL,
            candidate_count INTEGER NOT NULL,
            selected_route_id TEXT,
            model_file_sha256 TEXT,
            config_file_sha256 TEXT,
            config_snapshot_json TEXT NOT NULL,
            model_settings_json TEXT NOT NULL,
            error_message TEXT
        );

        CREATE TABLE IF NOT EXISTS test_results (
            result_id INTEGER PRIMARY KEY AUTOINCREMENT,
            run_id TEXT NOT NULL REFERENCES test_runs(run_id),
            scenario_id TEXT,
            route_id TEXT NOT NULL,
            is_selected INTEGER NOT NULL,
            selection_score REAL,
            distance_km REAL,
            duration_min REAL,
            estimated_co2_kg REAL,
            retrieved_at TEXT,
            co2_model TEXT,
            data_source TEXT,
            route_record_json TEXT NOT NULL,
            model_result_json TEXT NOT NULL
        );

        CREATE INDEX IF NOT EXISTS idx_test_results_run_id
            ON test_results(run_id);
        CREATE INDEX IF NOT EXISTS idx_test_results_scenario_id
            ON test_results(scenario_id);
        """
    )
    return connection


def start_test_run(
    *,
    model_name: str,
    route_records: list[dict[str, Any]],
    model_settings: dict[str, Any],
    model_file: Path,
    config_file: Path,
) -> str:
    """Create a visible run record before model evaluation begins."""
    run_id = str(uuid.uuid4())
    config_snapshot: Any = {}
    try:
        config_snapshot = json.loads(config_file.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        config_snapshot = {"read_error": "Configuration snapshot could not be read"}

    scenario_ids = sorted({
        str(route.get("scenario_id") or route.get("test_id"))
        for route in route_records
        if route.get("scenario_id") is not None or route.get("test_id") is not None
    })

    with closing(_connect()) as connection, connection:
        connection.execute(
            """
            INSERT INTO test_runs (
                run_id, started_at, run_type, model_name, status,
                scenario_ids_json, candidate_count, model_file_sha256,
                config_file_sha256, config_snapshot_json, model_settings_json
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                run_id,
                _now_utc(),
                "route_selection",
                model_name,
                "running",
                _json(scenario_ids),
                len(route_records),
                _sha256(model_file),
                _sha256(config_file),
                _json(config_snapshot),
                _json(model_settings),
            ),
        )
    return run_id


def finish_test_run(
    run_id: str,
    *,
    route_records: list[dict[str, Any]],
    model_results: list[dict[str, Any]],
    selected_route_id: str | None,
    status: str,
    error_message: str | None = None,
) -> None:
    """Save route-level input/output rows and close the run record."""
    result_by_index = model_results
    with closing(_connect()) as connection, connection:
        for index, route in enumerate(route_records):
            model_result = result_by_index[index] if index < len(result_by_index) else {}
            result_ready = bool(model_result.get("ready"))
            connection.execute(
                """
                INSERT INTO test_results (
                    run_id, scenario_id, route_id, is_selected, selection_score,
                    distance_km, duration_min, estimated_co2_kg, retrieved_at,
                    co2_model, data_source, route_record_json, model_result_json
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    run_id,
                    route.get("scenario_id") or route.get("test_id"),
                    str(route.get("route_id", f"route_{index + 1}")),
                    int(str(route.get("route_id")) == str(selected_route_id)),
                    model_result.get("score") if result_ready else None,
                    route.get("distance_km"),
                    route.get("duration_min"),
                    route.get("estimated_co2_kg"),
                    route.get("retrieved_at"),
                    route.get("co2_model"),
                    route.get("data_source"),
                    _json(route),
                    _json(model_result),
                ),
            )

        connection.execute(
            """
            UPDATE test_runs
            SET finished_at = ?, status = ?, selected_route_id = ?, error_message = ?
            WHERE run_id = ?
            """,
            (_now_utc(), status, selected_route_id, error_message, run_id),
        )

