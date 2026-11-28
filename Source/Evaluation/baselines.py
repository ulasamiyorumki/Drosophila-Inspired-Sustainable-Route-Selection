"""Neutral route baselines reviewed against the project's earlier baseline code."""
from __future__ import annotations

import math
import random
from typing import Any


def _circular_error(a: float, b: float) -> float:
    return abs((float(a) - float(b) + 180.0) % 360.0 - 180.0)


def baseline_choices(routes: list[dict[str, Any]], seed: int = 42) -> dict[str, str | None]:
    if not routes:
        return {f"B{i}": None for i in range(1, 6)}
    route_id = lambda r: str(r["route_id"])
    b1 = min(routes, key=lambda r: (float(r.get("distance_km") or math.inf), route_id(r)))
    b2 = min(routes, key=lambda r: (float(r.get("duration_min") or math.inf), route_id(r)))
    b3 = min(routes, key=lambda r: (float(r.get("estimated_co2_kg") or math.inf), route_id(r)))
    rng = random.Random(seed)
    b4 = rng.choice(sorted(routes, key=route_id))

    def heading_cost(route: dict[str, Any]) -> float:
        steps = route.get("steps") or []
        weighted = [(s, max(float(s.get("duration_sec", float(s.get("duration_min", 0)) * 60)), 0.001)) for s in steps]
        if not weighted:
            return _circular_error(route.get("initial_heading_deg", 0), route.get("destination_bearing_deg", 0))
        total = sum(w for _, w in weighted)
        return sum(_circular_error(s.get("heading_deg", 0), s.get("goal_bearing_deg", 0)) * w for s, w in weighted) / total
    b5 = min(routes, key=lambda r: (heading_cost(r), route_id(r)))
    return {"B1": route_id(b1), "B2": route_id(b2), "B3": route_id(b3), "B4": route_id(b4), "B5": route_id(b5)}


def agreement(selected: str | None, baselines: dict[str, str | None]) -> dict[str, bool]:
    return {key: selected == value for key, value in baselines.items()}
