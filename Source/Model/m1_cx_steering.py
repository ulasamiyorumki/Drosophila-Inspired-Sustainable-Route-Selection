"""
Primary Model M1: Drosophila Central Complex (CX) Steering SNN
Drosophila-Inspired Sustainable Route Selection Project

Biological inspiration:
- E-PG neurons (Ellipsoid Body / Protocerebral Bridge): Current heading representation [Literature: Green et al. 2017; Kim et al. 2017]
- FC2 neurons (Fan-shaped Body): Goal direction representation [Literature: Mussells Pires et al. 2024]
- PFL3 Left and Right populations: Heading-to-goal phase-shifted comparator [Literature: Westeinde et al. 2024]
- Descending steering command: s(t) = PFL3_R - PFL3_L [Literature: Rayshubskiy et al. 2024/2025; Westeinde et al. 2024]

Readout mechanism (Engineering abstraction):
- Cumulative steering effort: mean over route time of |s(t)|
- Route with minimum effort is selected as the bio-inspired choice.

NO cost weights (distance, travel time, CO2) enter M1 as inputs.
Speed enters solely as the duration budget for each segment.
"""

import math
import random
from typing import List, Dict, Any, Tuple, Optional
import numpy as np


class CXSteeringSNN:
    """
    Spiking / firing-rate computational abstraction of the Drosophila
    E-PG + FC2 -> PFL3 L/R steering circuit.
    
    Parameters are tagged according to the project specifications:
    - [literature]: Sourced from published neurobiology papers.
    - [connectome]: Observed in Janelia Male CNS v1.0.
    - [assumption]: Explicit engineering/computational modeling choices.
    """

    def __init__(
        self,
        num_columns: int = 16,
        phase_offset_deg: float = 45.0,
        tau_m: float = 0.02,
        v_thresh: float = 1.0,
        noise_std: float = 0.02,
        seed: Optional[int] = 42,
        mode: str = "base",
        alpha_pfl2: float = 1.5
    ):
        """
        Initialize the CX steering circuit parameters.

        Args:
            num_columns: Number of angular columns [ASSUMPTION: 16 wedges of Ellipsoid Body;
                         protocerebral bridge has 18 glomeruli. Discretization pending BIO2].
            phase_offset_deg: Symmetrical phase shift between E-PG and PFL3 L/R
                              [ASSUMPTION: Westeinde et al. 2024 and Mussells Pires et al. 2024
                              establish directional shift in PFL3 anatomical innervation; the
                              numerical value of ±45.0 degrees is an unverified discrete modeling
                              assumption pending exact BIO2 parameter table].
            tau_m: Membrane time constant in seconds [ASSUMPTION: 20 ms].
            v_thresh: Firing threshold for LIF integration [ASSUMPTION: 1.0].
            noise_std: Standard deviation of Gaussian membrane noise [ASSUMPTION: 0.02].
            seed: Random seed for deterministic reproducibility.
            mode: Readout model mode: 'base' (pure |PFL3_R - PFL3_L| steering error) or
                  'pfl2' (compensated with PFL2 anti-goal term to prevent false nulling).
            alpha_pfl2: Weight of the PFL2 anti-goal penalty in compensated mode [assumption: 1.5].
        """
        self.num_columns = num_columns
        self.phase_offset_rad = math.radians(phase_offset_deg)
        self.tau_m = tau_m
        self.v_thresh = v_thresh
        self.noise_std = noise_std
        self.seed = seed
        self.mode = mode.lower()
        self.alpha_pfl2 = alpha_pfl2

        # Column preferred angles evenly distributed over [0, 2*pi) [assumption]
        self.column_angles = np.linspace(0, 2 * np.pi, num_columns, endpoint=False)

        # Seed random generator
        if self.seed is not None:
            np.random.seed(self.seed)
            random.seed(self.seed)

    def encode_bump(self, angle_deg: float, kappa: float = 2.0) -> np.ndarray:
        """
        Encode a continuous compass angle (degrees) into an activity bump across columns.
        Uses a circular von Mises-like cosine profile [assumption].
        
        A_j = max(0, cos(phi_j - angle))^kappa
        """
        angle_rad = math.radians(angle_deg % 360.0)
        diff = np.cos(self.column_angles - angle_rad)
        bump = np.maximum(0.0, diff) ** kappa
        # Normalize sum to 1.0 for numerical stability
        norm = np.sum(bump)
        return bump / norm if norm > 0 else bump

    def compute_cx_inputs(self, heading_deg: float, goal_deg: float) -> Tuple[float, float, float]:
        """
        Compute total drive to PFL3-Left, PFL3-Right, and PFL2 populations.
        
        In Drosophila CX:
        - PFL3-R receives E-PG shifted by -Delta_phi (to the right) and FC2 goal input.
        - PFL3-L receives E-PG shifted by +Delta_phi (to the left) and FC2 goal input.
        - PFL2 neurons receive unshifted E-PG and anti-goal (goal + pi) FC/hDelta input,
          firing maximally when heading is 180 degrees away from the goal to resolve
          the 'false nulling' problem [literature: Westeinde et al. 2024].
        """
        heading_rad = math.radians(heading_deg % 360.0)
        goal_rad = math.radians(goal_deg % 360.0)

        # PFL3-Right input: E-PG shifted right (+phase_offset in clockwise coordinates) aligned with goal
        epg_drive_r = np.maximum(0.0, np.cos(self.column_angles - (heading_rad + self.phase_offset_rad)))
        # PFL3-Left input: E-PG shifted left (-phase_offset in clockwise coordinates) aligned with goal
        epg_drive_l = np.maximum(0.0, np.cos(self.column_angles - (heading_rad - self.phase_offset_rad)))
        # FC2 goal drive
        fc2_drive = np.maximum(0.0, np.cos(self.column_angles - goal_rad))

        # PFL2 unshifted heading and anti-goal drive (shifted by pi)
        epg_center = np.maximum(0.0, np.cos(self.column_angles - heading_rad))
        pfl2_antigoal = np.maximum(0.0, np.cos(self.column_angles - (goal_rad + np.pi)))

        # Summed synaptic coincidence across columns [literature: Westeinde et al. 2024]
        drive_r = float(np.sum(epg_drive_r * fc2_drive))
        drive_l = float(np.sum(epg_drive_l * fc2_drive))
        drive_pfl2 = float(np.sum(epg_center * pfl2_antigoal))

        return drive_r, drive_l, drive_pfl2

    def compute_pfl3_inputs(self, heading_deg: float, goal_deg: float) -> Tuple[float, float]:
        """Backward-compatible helper returning PFL3 (drive_r, drive_l)."""
        dr, dl, _ = self.compute_cx_inputs(heading_deg, goal_deg)
        return dr, dl

    def simulate_segment(
        self,
        heading_deg: float,
        goal_deg: float,
        duration_sec: float,
        dt: float = 0.05,
        rng: Optional[np.random.RandomState] = None
    ) -> Dict[str, Any]:
        """
        Simulate PFL3-L, PFL3-R, and PFL2 membrane dynamics for the duration of one route segment.
        """
        if duration_sec <= 0:
            duration_sec = dt

        n_steps = max(1, int(round(duration_sec / dt)))
        drive_r, drive_l, drive_pfl2 = self.compute_cx_inputs(heading_deg, goal_deg)

        v_r = 0.0
        v_l = 0.0
        v_pfl2 = 0.0
        steering_signals = []
        pfl2_signals = []

        local_rng = rng if rng is not None else np.random.RandomState(self.seed)

        for _ in range(n_steps):
            noise_r = local_rng.normal(0, self.noise_std)
            noise_l = local_rng.normal(0, self.noise_std)
            noise_pfl2 = local_rng.normal(0, self.noise_std)

            # Leaky integrate dynamics with noise [assumption]
            dv_r = (-v_r + drive_r + noise_r) * (dt / self.tau_m)
            dv_l = (-v_l + drive_l + noise_l) * (dt / self.tau_m)
            dv_pfl2 = (-v_pfl2 + drive_pfl2 + noise_pfl2) * (dt / self.tau_m)

            v_r = max(0.0, v_r + dv_r)
            v_l = max(0.0, v_l + dv_l)
            v_pfl2 = max(0.0, v_pfl2 + dv_pfl2)

            # Steering command: s(t) = PFL3_R - PFL3_L [literature: Westeinde 2024]
            s_t = v_r - v_l
            steering_signals.append(s_t)
            pfl2_signals.append(v_pfl2)

        mean_s = float(np.mean(steering_signals))
        mean_abs_s = float(np.mean(np.abs(steering_signals)))
        mean_pfl2 = float(np.mean(pfl2_signals))
        compensated_effort = float(np.mean(np.abs(steering_signals) + self.alpha_pfl2 * np.array(pfl2_signals)))

        return {
            "drive_r": drive_r,
            "drive_l": drive_l,
            "drive_pfl2": drive_pfl2,
            "mean_steering": mean_s,
            "mean_abs_steering": mean_abs_s,
            "mean_pfl2": mean_pfl2,
            "compensated_effort": compensated_effort,
            "duration_sec": duration_sec,
            "steps": n_steps
        }

    def evaluate_route(self, route: Dict[str, Any]) -> Dict[str, Any]:
        """
        Evaluate a candidate route through the CX steering circuit.
        Computes both pure PFL3 steering effort (effort_base) and PFL2-compensated effort.
        Also tracks backward time (heading error > 90 deg).
        """
        steps = route.get("steps", [])
        rng = np.random.RandomState(self.seed)

        if not steps:
            theta = route.get("initial_heading_deg", 0.0)
            goal = route.get("destination_bearing_deg", 0.0)
            dur = route.get("duration_sec", 60.0)
            res = self.simulate_segment(theta, goal, dur, rng=rng)
            diff = abs((abs(theta - goal) + 180.0) % 360.0 - 180.0)
            back_ratio = 1.0 if diff > 90.0 else 0.0
            eff_score = res["compensated_effort"] if self.mode == "pfl2" else res["mean_abs_steering"]
            return {
                "route_id": route["route_id"],
                "effort_score": round(eff_score, 4),
                "effort_base": round(res["mean_abs_steering"], 4),
                "effort_pfl2": round(res["compensated_effort"], 4),
                "backward_time_ratio": round(back_ratio, 4),
                "step_evaluations": [res]
            }

        total_weighted_base = 0.0
        total_weighted_pfl2 = 0.0
        total_duration = 0.0
        total_backward_sec = 0.0
        step_evals = []

        for step in steps:
            theta_i = step.get("heading_deg", 0.0)
            goal_i = step.get("goal_bearing_deg", route.get("destination_bearing_deg", 0.0))
            dur_i = step.get("duration_sec", 1.0)
            if dur_i <= 0:
                dur_i = 1.0

            res = self.simulate_segment(theta_i, goal_i, dur_i, rng=rng)
            step_evals.append(res)

            total_weighted_base += res["mean_abs_steering"] * dur_i
            total_weighted_pfl2 += res["compensated_effort"] * dur_i
            total_duration += dur_i

            # Check heading error relative to goal
            diff_ang = abs((abs(theta_i - goal_i) + 180.0) % 360.0 - 180.0)
            if diff_ang > 90.0:
                total_backward_sec += dur_i

        effort_base = total_weighted_base / total_duration if total_duration > 0 else 0.0
        effort_pfl2 = total_weighted_pfl2 / total_duration if total_duration > 0 else 0.0
        back_ratio = total_backward_sec / total_duration if total_duration > 0 else 0.0

        active_score = effort_pfl2 if self.mode == "pfl2" else effort_base

        return {
            "route_id": route["route_id"],
            "effort_score": round(active_score, 4),
            "effort_base": round(effort_base, 4),
            "effort_pfl2": round(effort_pfl2, 4),
            "backward_time_ratio": round(back_ratio, 4),
            "backward_time_sec": round(total_backward_sec, 2),
            "total_duration_sec": total_duration,
            "step_evaluations": step_evals
        }

    def select_route(self, routes: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Select one route from predefined candidate routes with the lowest steering effort.
        Tie-break rule: select lowest route_id deterministically.
        """
        if not routes:
            raise ValueError("Candidate route list is empty.")

        evaluated = []
        for r in routes:
            ev = self.evaluate_route(r)
            evaluated.append((ev["effort_score"], r["route_id"], ev, r))

        # Sort by effort ascending; break ties by route_id
        evaluated.sort(key=lambda item: (item[0], item[1]))
        best_effort, best_id, best_ev, best_route = evaluated[0]

        all_scores = {r["route_id"]: ev["effort_score"] for _, _, ev, r in evaluated}
        all_backwards = {r["route_id"]: ev["backward_time_ratio"] for _, _, ev, r in evaluated}

        m_id = "M1_PFL2" if self.mode == "pfl2" else "M1"
        m_name = (
            "CX Steering SNN (PFL2 Compensated)" if self.mode == "pfl2"
            else "CX Steering SNN (PFL3 Base)"
        )

        return {
            "method_id": m_id,
            "method_name": m_name,
            "selected_route_id": best_id,
            "selected_route": best_route,
            "score_value": best_effort,
            "score_unit": "mean_abs_steering_effort",
            "all_scores": all_scores,
            "all_backward_ratios": all_backwards,
            "evaluation_details": best_ev,
            "seed": self.seed
        }


# =====================================================================
# UNIT TESTS & SANITY VERIFICATION (SW6)
# =====================================================================
def run_m1_unit_tests() -> bool:
    """
    Run functional sanity checks mandated by project specifications:
    1. Goal to the right of heading -> PFL3_R > PFL3_L -> s > 0 (turn right).
    2. Goal to the left of heading -> PFL3_L > PFL3_R -> s < 0 (turn left).
    3. Goal straight ahead -> PFL3_R == PFL3_L -> s == 0.
    4. Symmetrical steering magnitudes for +45 deg and -45 deg errors.
    5. Determinism across runs with identical seed.
    """
    model = CXSteeringSNN(seed=123)

    # 1. Goal to the right: heading = 0 deg, goal = 45 deg
    d_r, d_l = model.compute_pfl3_inputs(heading_deg=0.0, goal_deg=45.0)
    assert d_r > d_l, f"Test 1 Failed: Expected PFL3_R > PFL3_L, got R={d_r}, L={d_l}"
    res_right = model.simulate_segment(heading_deg=0.0, goal_deg=45.0, duration_sec=1.0)
    assert res_right["mean_steering"] > 0, f"Test 1 Failed: Expected s > 0 for right goal, got {res_right['mean_steering']}"

    # 2. Goal to the left: heading = 0 deg, goal = 315 deg (-45 deg)
    d_r2, d_l2 = model.compute_pfl3_inputs(heading_deg=0.0, goal_deg=315.0)
    assert d_l2 > d_r2, f"Test 2 Failed: Expected PFL3_L > PFL3_R, got R={d_r2}, L={d_l2}"
    res_left = model.simulate_segment(heading_deg=0.0, goal_deg=315.0, duration_sec=1.0)
    assert res_left["mean_steering"] < 0, f"Test 2 Failed: Expected s < 0 for left goal, got {res_left['mean_steering']}"

    # 3. Goal straight ahead: heading = 90 deg, goal = 90 deg
    d_r3, d_l3 = model.compute_pfl3_inputs(heading_deg=90.0, goal_deg=90.0)
    assert math.isclose(d_r3, d_l3, rel_tol=1e-5), f"Test 3 Failed: Expected R == L, got R={d_r3}, L={d_l3}"

    # 4. Symmetry: |s_right| ~= |s_left|
    assert math.isclose(d_r, d_l2, rel_tol=1e-5) and math.isclose(d_l, d_r2, rel_tol=1e-5), (
        f"Test 4 Failed: Asymmetry in drives: right({d_r}, {d_l}) vs left({d_r2}, {d_l2})"
    )

    # 5. Determinism test
    m_a = CXSteeringSNN(seed=999)
    m_b = CXSteeringSNN(seed=999)
    r_a = m_a.simulate_segment(0.0, 30.0, 2.0)["mean_steering"]
    r_b = m_b.simulate_segment(0.0, 30.0, 2.0)["mean_steering"]
    assert math.isclose(r_a, r_b, rel_tol=1e-9), f"Test 5 Failed: Non-deterministic output: {r_a} != {r_b}"

    return True


if __name__ == "__main__":
    print("Running M1 CX Steering SNN unit tests...")
    if run_m1_unit_tests():
        print("ALL M1 UNIT TESTS PASSED SUCCESSFULLY! (Heading-Goal steering verified)")
