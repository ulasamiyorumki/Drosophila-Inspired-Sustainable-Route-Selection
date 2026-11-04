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
        seed: Optional[int] = 42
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
        """
        self.num_columns = num_columns
        self.phase_offset_rad = math.radians(phase_offset_deg)
        self.tau_m = tau_m
        self.v_thresh = v_thresh
        self.noise_std = noise_std
        self.seed = seed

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

    def compute_pfl3_inputs(self, heading_deg: float, goal_deg: float) -> Tuple[float, float]:
        """
        Compute total drive to PFL3-Left and PFL3-Right populations.
        
        In Drosophila CX, PFL3-R receives E-PG shifted by -Delta_phi (to the right)
        and FC2 goal input. When goal is to the right of heading, PFL3-R activity
        is higher than PFL3-L, triggering a right turn [literature: Westeinde et al. 2024].
        """
        # E-PG heading bump with phase shifts
        heading_rad = math.radians(heading_deg % 360.0)
        goal_rad = math.radians(goal_deg % 360.0)

        # PFL3-Right input: E-PG shifted right (+phase_offset in clockwise coordinates) aligned with goal
        epg_drive_r = np.maximum(0.0, np.cos(self.column_angles - (heading_rad + self.phase_offset_rad)))
        # PFL3-Left input: E-PG shifted left (-phase_offset in clockwise coordinates) aligned with goal
        epg_drive_l = np.maximum(0.0, np.cos(self.column_angles - (heading_rad - self.phase_offset_rad)))

        # FC2 goal drive
        fc2_drive = np.maximum(0.0, np.cos(self.column_angles - goal_rad))

        # Summed synaptic coincidence across columns [literature: Westeinde et al. 2024]
        drive_r = float(np.sum(epg_drive_r * fc2_drive))
        drive_l = float(np.sum(epg_drive_l * fc2_drive))

        return drive_r, drive_l

    def simulate_segment(
        self,
        heading_deg: float,
        goal_deg: float,
        duration_sec: float,
        dt: float = 0.05,
        rng: Optional[np.random.RandomState] = None
    ) -> Dict[str, Any]:
        """
        Simulate PFL3-L and PFL3-R membrane dynamics for the duration of one route segment.
        
        Args:
            heading_deg: Compass bearing of segment (theta_i).
            goal_deg: Compass bearing to destination (g_i).
            duration_sec: ORS duration budget for this segment.
            dt: Simulation time step in seconds [assumption: 50 ms].
            rng: Optional dedicated RandomState for determinism.
            
        Returns:
            Dictionary containing average steering signal and trajectory.
        """
        if duration_sec <= 0:
            duration_sec = dt

        n_steps = max(1, int(round(duration_sec / dt)))
        drive_r, drive_l = self.compute_pfl3_inputs(heading_deg, goal_deg)

        v_r = 0.0
        v_l = 0.0
        steering_signals = []

        local_rng = rng if rng is not None else np.random.RandomState(self.seed)

        for _ in range(n_steps):
            noise_r = local_rng.normal(0, self.noise_std)
            noise_l = local_rng.normal(0, self.noise_std)

            # Leaky integrate dynamics with noise [assumption]
            dv_r = (-v_r + drive_r + noise_r) * (dt / self.tau_m)
            dv_l = (-v_l + drive_l + noise_l) * (dt / self.tau_m)

            v_r = max(0.0, v_r + dv_r)
            v_l = max(0.0, v_l + dv_l)

            # Steering command: s(t) = PFL3_R - PFL3_L [literature: Westeinde 2024]
            # s > 0 -> steer right; s < 0 -> steer left
            s_t = v_r - v_l
            steering_signals.append(s_t)

        mean_s = float(np.mean(steering_signals))
        mean_abs_s = float(np.mean(np.abs(steering_signals)))

        return {
            "drive_r": drive_r,
            "drive_l": drive_l,
            "mean_steering": mean_s,
            "mean_abs_steering": mean_abs_s,
            "duration_sec": duration_sec,
            "steps": n_steps
        }

    def evaluate_route(self, route: Dict[str, Any]) -> Dict[str, Any]:
        """
        Evaluate a candidate route through the CX steering circuit.
        
        Readout rule [Section 4.3]:
        effort(route) = mean over route time of |s(t)| (cumulative heading-goal correction)
        """
        steps = route.get("steps", [])
        rng = np.random.RandomState(self.seed)

        if not steps:
            # Fallback for routes with single step or raw coordinate line
            theta = route.get("initial_heading_deg", 0.0)
            goal = route.get("destination_bearing_deg", 0.0)
            dur = route.get("duration_sec", 60.0)
            res = self.simulate_segment(theta, goal, dur, rng=rng)
            effort = res["mean_abs_steering"]
            return {
                "route_id": route["route_id"],
                "effort_score": round(effort, 4),
                "step_evaluations": [res]
            }

        total_weighted_effort = 0.0
        total_duration = 0.0
        step_evals = []

        for step in steps:
            theta_i = step.get("heading_deg", 0.0)
            goal_i = step.get("goal_bearing_deg", route.get("destination_bearing_deg", 0.0))
            dur_i = step.get("duration_sec", 1.0)
            if dur_i <= 0:
                dur_i = 1.0

            res = self.simulate_segment(theta_i, goal_i, dur_i, rng=rng)
            step_evals.append(res)

            total_weighted_effort += res["mean_abs_steering"] * dur_i
            total_duration += dur_i

        mean_route_effort = total_weighted_effort / total_duration if total_duration > 0 else 0.0

        return {
            "route_id": route["route_id"],
            "effort_score": round(mean_route_effort, 4),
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

        return {
            "method_id": "M1",
            "method_name": "CX Steering SNN (E-PG/FC2 -> PFL3)",
            "selected_route_id": best_id,
            "selected_route": best_route,
            "score_value": best_effort,
            "score_unit": "mean_abs_steering_effort",
            "all_scores": all_scores,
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
