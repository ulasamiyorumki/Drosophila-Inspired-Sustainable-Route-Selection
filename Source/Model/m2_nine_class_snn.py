"""Eight-class LIF decision path with a parallel hDeltaB recording population.

Every class is an explicit spiking population. Known biological roles guide the
network layout; uncertain weights and the hDeltaB branch are marked as project
assumptions. This is not a cell-by-cell reconstruction of the fly brain.
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Any

import numpy as np


ROOT = Path(__file__).resolve().parents[2]
PARAMS_FILE = ROOT / "Source/Model/config/m2_nine_class_snn_assumptions.json"
CLASS_ORDER = ["E-PG", "P-EN", "Delta7", "FC2", "hDeltaB", "PFL3", "PFL2", "DNa02", "DNa03"]
MODEL_LABEL = "eight-class decision path + parallel hDeltaB record"


def _read_params() -> dict[str, float]:
    raw = json.loads(PARAMS_FILE.read_text(encoding="utf-8"))["parameters"]
    return {k: float(v["value"]) for k, v in raw.items() if isinstance(v["value"], (int, float))}


def _wrap_deg(value: float) -> float:
    return (value + 180.0) % 360.0 - 180.0


class LIFPopulation:
    """Vector population of leaky integrate-and-fire neurons."""

    def __init__(self, size: int, tau_s: float, threshold: float = 1.0, reset: float = 0.0):
        self.v = np.zeros(size, dtype=float)
        self.tau_s = tau_s
        self.threshold = threshold
        self.reset = reset

    def step(self, current: np.ndarray, dt_s: float) -> np.ndarray:
        self.v += (-self.v + current) * (dt_s / self.tau_s)
        spikes = self.v >= self.threshold
        self.v[spikes] = self.reset
        return spikes.astype(float)


class EightClassDecisionPathSNN:
    """LIF implementation with one population per named class.

    The model is a route-evaluation abstraction: ORS road steps set the sensory
    conditions, then a short neural response window is simulated for each step.
    The returned route cost is the duration-weighted bilateral motor output.
    """

    def __init__(self, enabled_count: int = 9, enabled_classes: set[str] | None = None):
        if not 0 <= enabled_count <= 9:
            raise ValueError("enabled_count must be between 0 and 9")
        if enabled_classes is None:
            self.enabled = set(CLASS_ORDER[:enabled_count])
        else:
            unknown = set(enabled_classes) - set(CLASS_ORDER)
            if unknown:
                raise ValueError(f"unknown class names: {sorted(unknown)}")
            self.enabled = set(enabled_classes)
        p = _read_params()
        self.n = int(p["num_columns"])
        self.phase_deg = p["phase_offset_deg"]
        self.kappa = p["kappa"]
        self.alpha_pfl2 = p["alpha_pfl2"]
        self.tau_s = p["tau_m_s"]
        self.threshold = p["threshold"]
        self.reset = p["reset"]
        self.dt_s = p["dt_s"]
        self.settle_steps = int(p["response_window_steps"])
        self.trace_tau_s = p["synaptic_trace_tau_s"]
        self.delta7_inhibition_strength = p["delta7_inhibition_strength"]
        self.angles = np.linspace(0.0, 2.0 * np.pi, self.n, endpoint=False)
        self._new_populations()

    def _new_populations(self) -> None:
        pop = lambda n: LIFPopulation(n, self.tau_s, self.threshold, self.reset)
        self.epg = pop(self.n)
        self.pen_cw = pop(self.n)
        self.pen_ccw = pop(self.n)
        self.delta7 = pop(self.n)
        self.fc2 = pop(self.n)
        self.hdelta_b = pop(self.n)
        self.pfl3_r = pop(self.n)
        self.pfl3_l = pop(self.n)
        self.pfl2 = pop(self.n)
        self.dna02 = pop(2)
        self.dna03 = pop(2)
        self.last_epg = np.zeros(self.n)
        self.last_delta7 = np.zeros(self.n)
        self.last_pen = np.zeros(self.n)
        self.last_fc2 = np.zeros(self.n)
        self.last_hdelta = np.zeros(self.n)
        self.last_pfl3_r = np.zeros(self.n)
        self.last_pfl3_l = np.zeros(self.n)
        self.last_pfl2 = np.zeros(self.n)
        self.epg_trace = np.zeros(self.n)
        self.fc2_trace = np.zeros(self.n)
        self.delta7_trace = np.zeros(self.n)
        self.pfl3_r_trace = np.zeros(self.n)
        self.pfl3_l_trace = np.zeros(self.n)
        self.pfl2_trace = np.zeros(self.n)
        self.dna03_trace = np.zeros(2)

    def _bump(self, degrees: float) -> np.ndarray:
        raw = np.maximum(0.0, np.cos(self.angles - math.radians(degrees))) ** self.kappa
        maximum = float(raw.max())
        return raw / maximum if maximum else raw

    @staticmethod
    def _unit_rate(spikes: np.ndarray, steps: int) -> np.ndarray:
        # Normalize spike counts to a population activation in [0, 1].
        return np.clip(spikes / max(1.0, steps * 0.25), 0.0, 1.0)

    def _window(self, heading_deg: float, goal_deg: float, turn_deg: float, travel_deg: float) -> tuple[float, float, float]:
        epg_target = self._bump(heading_deg)
        fc2_target = self._bump(goal_deg)
        hdelta_target = self._bump(travel_deg)
        anti_goal = self._bump(goal_deg + 180.0)
        epg_counts = np.zeros(self.n)
        fc2_counts = np.zeros(self.n)
        hdelta_counts = np.zeros(self.n)
        pfl3_r_counts = np.zeros(self.n)
        pfl3_l_counts = np.zeros(self.n)
        pfl2_counts = np.zeros(self.n)
        dna02_counts = np.zeros(2)
        dna03_counts = np.zeros(2)

        pen_mag = min(abs(turn_deg) / 45.0, 1.0)
        pen_target = epg_target * pen_mag
        pen_cw_current = 1.45 * pen_target if turn_deg > 0 else np.zeros(self.n)
        pen_ccw_current = 1.45 * pen_target if turn_deg < 0 else np.zeros(self.n)
        # A 45-degree phase in 16 columns is a 2-column shift.
        shift = int(round(self.phase_deg / (360.0 / self.n)))
        synaptic_fraction = self.dt_s / self.trace_tau_s

        for _ in range(self.settle_steps):
            if "P-EN" in self.enabled:
                sp_cw = self.pen_cw.step(pen_cw_current, self.dt_s)
                sp_ccw = self.pen_ccw.step(pen_ccw_current, self.dt_s)
                pen_sp = np.maximum(sp_cw, sp_ccw)
                self.last_pen = pen_sp
            else:
                pen_sp = np.zeros(self.n)

            if "Delta7" in self.enabled:
                # Assumption: Δ7's long-range PB pattern is approximated by
                # opposing input from columns seven positions away.
                d7_input = 1.35 * (np.roll(self.last_epg, 7) + np.roll(self.last_epg, -7))
                d7_sp = self.delta7.step(d7_input, self.dt_s)
                self.delta7_trace += synaptic_fraction * (d7_sp - self.delta7_trace)
                inhibition = self.delta7_inhibition_strength * (np.roll(self.delta7_trace, 7) + np.roll(self.delta7_trace, -7))
                self.last_delta7 = d7_sp
            else:
                inhibition = np.zeros(self.n)

            if "E-PG" in self.enabled:
                pen_exc = 0.20 * (np.roll(pen_sp, 1) + np.roll(pen_sp, -1)) if "P-EN" in self.enabled else 0.0
                epg_current = np.maximum(0.0, 0.45 + 1.55 * epg_target + pen_exc - inhibition)
                self.last_epg = self.epg.step(epg_current, self.dt_s)
                self.epg_trace += synaptic_fraction * (self.last_epg - self.epg_trace)
            else:
                self.last_epg = np.zeros(self.n)

            if "FC2" in self.enabled:
                self.last_fc2 = self.fc2.step(0.45 + 1.55 * fc2_target, self.dt_s)
                self.fc2_trace += synaptic_fraction * (self.last_fc2 - self.fc2_trace)
            else:
                self.last_fc2 = np.zeros(self.n)

            if "hDeltaB" in self.enabled:
                # Parallel representation only: anatomy shows hΔB→PFL3 edges,
                # but their functional contribution is not parameterized here.
                self.last_hdelta = self.hdelta_b.step(0.45 + 1.55 * hdelta_target, self.dt_s)
            else:
                self.last_hdelta = np.zeros(self.n)

            if "PFL3" in self.enabled and "E-PG" in self.enabled and "FC2" in self.enabled:
                epg_r = np.roll(self.last_epg, shift)
                epg_l = np.roll(self.last_epg, -shift)
                self.last_pfl3_r = self.pfl3_r.step(16.0 * epg_r * self.fc2_trace, self.dt_s)
                self.last_pfl3_l = self.pfl3_l.step(16.0 * epg_l * self.fc2_trace, self.dt_s)
                self.pfl3_r_trace += synaptic_fraction * (self.last_pfl3_r - self.pfl3_r_trace)
                self.pfl3_l_trace += synaptic_fraction * (self.last_pfl3_l - self.pfl3_l_trace)
            else:
                self.last_pfl3_r = self.last_pfl3_l = np.zeros(self.n)

            if "PFL2" in self.enabled and "E-PG" in self.enabled and "FC2" in self.enabled:
                self.last_pfl2 = self.pfl2.step(16.0 * self.epg_trace * anti_goal, self.dt_s)
                self.pfl2_trace += synaptic_fraction * (self.last_pfl2 - self.pfl2_trace)
            else:
                self.last_pfl2 = np.zeros(self.n)

            if "DNa03" in self.enabled:
                # Literature-supported circuit motif: PFL3 and PFL2 drive DNa03;
                # DNa03 is an indirect input to DNa02. Numerical gains are M2 assumptions.
                gain_input = self.alpha_pfl2 * float(self.pfl2_trace.sum())
                d03_in = np.array([
                    3.2 * self.pfl3_r_trace.sum() + 2.0 * gain_input,
                    3.2 * self.pfl3_l_trace.sum() + 2.0 * gain_input,
                ])
                dna03_sp = self.dna03.step(d03_in, self.dt_s)
                self.dna03_trace += synaptic_fraction * (dna03_sp - self.dna03_trace)
            else:
                dna03_sp = np.zeros(2)
                self.dna03_trace *= (1.0 - synaptic_fraction)

            if "DNa02" in self.enabled:
                # DNa02 receives the direct PFL3 branch and the indirect DNa03 branch.
                d02_in = np.array([
                    4.0 * self.pfl3_r_trace.sum() + 2.0 * self.dna03_trace[0],
                    4.0 * self.pfl3_l_trace.sum() + 2.0 * self.dna03_trace[1],
                ])
                dna02_sp = self.dna02.step(d02_in, self.dt_s)
            else:
                dna02_sp = np.zeros(2)

            epg_counts += self.last_epg
            fc2_counts += self.last_fc2
            hdelta_counts += self.last_hdelta
            pfl3_r_counts += self.last_pfl3_r
            pfl3_l_counts += self.last_pfl3_l
            pfl2_counts += self.last_pfl2
            dna02_counts += dna02_sp
            dna03_counts += dna03_sp

        # Store the last window's mean firing rates for route-level integration.
        scale = float(self.settle_steps)
        self.last_epg = epg_counts / scale
        self.last_fc2 = fc2_counts / scale
        self.last_hdelta = hdelta_counts / scale
        self.last_pfl3_r = pfl3_r_counts / scale
        self.last_pfl3_l = pfl3_l_counts / scale
        self.last_pfl2 = pfl2_counts / scale
        dna02_rate = dna02_counts / scale
        dna03_rate = dna03_counts / scale

        motor_output = abs(float(dna02_rate[0] - dna02_rate[1])) if "DNa02" in self.enabled else 0.0
        if "DNa02" not in self.enabled:
            # PFL3 output is a steering proxy until a descending output is added.
            motor_output = abs(float(self.last_pfl3_r.sum() - self.last_pfl3_l.sum()))
        return motor_output, float(np.mean(self.last_hdelta)), float(np.mean(self.last_pfl2))

    def evaluate_route(self, route: dict[str, Any]) -> dict[str, Any]:
        if not {"E-PG", "FC2", "PFL3"}.issubset(self.enabled):
            return {"ready": False, "score": None}
        self._new_populations()  # Each candidate route starts from the same resting state.
        steps = route.get("steps") or [{
            "heading_deg": route.get("initial_heading_deg", 0.0),
            "goal_bearing_deg": route.get("destination_bearing_deg", 0.0),
            "duration_sec": route.get("duration_sec", 1.0),
            "distance_km": route.get("distance_km", 0.0),
        }]
        previous = float(steps[0].get("heading_deg", 0.0))
        internal_heading = previous
        total_cost = 0.0
        total_duration = 0.0
        hdelta_values = []
        pfl2_values = []
        for step in steps:
            bearing = float(step.get("heading_deg", previous)) % 360.0
            turn = _wrap_deg(bearing - previous)
            if "P-EN" in self.enabled:
                internal_heading = (internal_heading + turn) % 360.0
                heading = internal_heading
            else:
                heading = bearing
            previous = bearing
            goal = float(step.get("goal_bearing_deg", route.get("destination_bearing_deg", 0.0))) % 360.0
            distance = max(float(step.get("distance_km", 0.0)), 0.0)
            travel_bearing = bearing  # ORS-derived road-segment direction; not live traffic.
            output, hdelta_rate, pfl2_rate = self._window(heading, goal, turn, travel_bearing)
            weight = max(float(step.get("duration_sec", 1.0)), 0.001)
            total_cost += output * weight
            total_duration += weight
            hdelta_values.append(hdelta_rate)
            pfl2_values.append(pfl2_rate)
        return {
            "ready": True,
            "score": total_cost / total_duration if total_duration else 0.0,
            "mean_hdelta_bump_rate": float(np.mean(hdelta_values)) if hdelta_values else 0.0,
            "mean_pfl2_rate": float(np.mean(pfl2_values)) if pfl2_values else 0.0,
        }

    def select_route(self, routes: list[dict[str, Any]]) -> tuple[str | None, dict[str, float]]:
        # Import here so the simulation can still be used without initializing
        # the database until a route-selection run is actually requested.
        import sys
        if str(ROOT) not in sys.path:
            sys.path.insert(0, str(ROOT))
        from Source.Database.sqlite_store import finish_test_run, start_test_run

        run_id = start_test_run(
            model_name=f"M2-v2 — {MODEL_LABEL}",
            route_records=routes,
            model_settings={
                "enabled_classes": sorted(self.enabled),
                "model_label": MODEL_LABEL,
            },
            model_file=Path(__file__).resolve(),
            config_file=PARAMS_FILE,
        )
        scored = []
        model_results = []
        try:
            for route in routes:
                result = self.evaluate_route(route)
                model_results.append(result)
                if result["ready"]:
                    scored.append((float(result["score"]), str(route["route_id"])))
        except Exception as exc:
            finish_test_run(
                run_id,
                route_records=routes,
                model_results=model_results,
                selected_route_id=None,
                status="error",
                error_message=f"{type(exc).__name__}: {exc}",
            )
            raise
        if not scored:
            finish_test_run(
                run_id,
                route_records=routes,
                model_results=model_results,
                selected_route_id=None,
                status="no_decision",
            )
            return None, {}
        scored.sort(key=lambda item: (item[0], item[1]))
        selected_route_id = scored[0][1]
        finish_test_run(
            run_id,
            route_records=routes,
            model_results=model_results,
            selected_route_id=selected_route_id,
            status="completed",
        )
        return selected_route_id, {route_id: score for score, route_id in scored}

