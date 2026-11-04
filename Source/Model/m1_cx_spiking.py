"""
Spiking Neural Network (LIF) Implementation of Drosophila PFL3/PFL2 Steering Circuit
Drosophila-Inspired Sustainable Route Selection Project

Addresses Task T3:
- Full Leaky Integrate-and-Fire (LIF) population dynamics with membrane leak,
  firing threshold, voltage reset, and absolute refractory period.
- E-PG and FC2 columnar input layers driving PFL3-R, PFL3-L, and PFL2 populations.
- Tagged biological/computational parameters per Ground Rule #1.
- Rate-vs-Spike equivalence test against Published PFL Model (T2).
"""

import math
import sys
from pathlib import Path
from typing import Dict, Any, Tuple, Optional, List
import numpy as np
import pandas as pd

# Ensure repo root is on sys.path
_repo_root = Path(__file__).resolve().parent.parent.parent
if str(_repo_root) not in sys.path:
    sys.path.insert(0, str(_repo_root))


class SpikingPFLModel:
    """
    True Spiking Neural Network (Leaky Integrate-and-Fire) implementation
    of the Drosophila CX steering circuit (E-PG + FC2 -> PFL3 L/R and PFL2).
    """

    def __init__(
        self,
        num_columns: int = 16,
        phase_offset_rad: float = math.pi / 4.0,  # [assumption: 45.0 deg]
        tau_m: float = 0.02,                      # [assumption: 20 ms]
        v_rest: float = 0.0,                      # [assumption: resting potential 0.0]
        v_reset: float = 0.0,                     # [assumption: reset potential 0.0]
        v_thresh: float = 1.0,                    # [assumption: threshold 1.0]
        t_refractory: float = 0.002,              # [assumption: 2 ms refractory period]
        input_gain: float = 25.0,                 # [assumption: current gain scaling to firing rate]
        noise_std: float = 0.05,                  # [assumption: subthreshold noise scale]
        dt: float = 0.001,                        # [assumption: 1 ms simulation step for spiking]
        seed: Optional[int] = 42
    ):
        self.num_columns = num_columns
        self.phase_offset_rad = phase_offset_rad
        self.tau_m = tau_m
        self.v_rest = v_rest
        self.v_reset = v_reset
        self.v_thresh = v_thresh
        self.t_refractory = t_refractory
        self.input_gain = input_gain
        self.noise_std = noise_std
        self.dt = dt
        self.seed = seed

        self.column_angles = np.linspace(0, 2 * np.pi, num_columns, endpoint=False)

    def simulate_lif_segment(
        self,
        heading_rad: float,
        goal_rad: float,
        duration_sec: float,
        rng: Optional[np.random.RandomState] = None
    ) -> Dict[str, Any]:
        """
        Simulate spiking dynamics of PFL3-R, PFL3-L, and PFL2 columnar populations
        over a segment duration using vectorized Euler integration of LIF equations.
        """
        if duration_sec <= 0:
            duration_sec = self.dt

        n_steps = max(1, int(round(duration_sec / self.dt)))
        local_rng = rng if rng is not None else np.random.RandomState(self.seed)

        # 1. Columnar coincidence currents
        epg_r = np.maximum(0.0, np.cos(self.column_angles - (heading_rad + self.phase_offset_rad)))
        epg_l = np.maximum(0.0, np.cos(self.column_angles - (heading_rad - self.phase_offset_rad)))
        epg_c = np.maximum(0.0, np.cos(self.column_angles - heading_rad))

        fc2 = np.maximum(0.0, np.cos(self.column_angles - goal_rad))
        fc2_anti = np.maximum(0.0, np.cos(self.column_angles - (goal_rad + np.pi)))

        # Injected currents per column
        i_r = (epg_r * fc2) * self.input_gain
        i_l = (epg_l * fc2) * self.input_gain
        i_p2 = (epg_c * fc2_anti) * self.input_gain

        # State vectors: membrane voltages and refractory timers
        v_r = np.full(self.num_columns, self.v_rest)
        v_l = np.full(self.num_columns, self.v_rest)
        v_p2 = np.full(self.num_columns, self.v_rest)

        ref_r = np.zeros(self.num_columns)
        ref_l = np.zeros(self.num_columns)
        ref_p2 = np.zeros(self.num_columns)

        spikes_r_count = 0
        spikes_l_count = 0
        spikes_p2_count = 0

        noise_scale = self.noise_std * math.sqrt(self.dt)

        for _ in range(n_steps):
            # Noise currents
            xi_r = local_rng.normal(0, noise_scale, self.num_columns)
            xi_l = local_rng.normal(0, noise_scale, self.num_columns)
            xi_p2 = local_rng.normal(0, noise_scale, self.num_columns)

            # Active (non-refractory) masks
            act_r = ref_r <= 0
            act_l = ref_l <= 0
            act_p2 = ref_p2 <= 0

            # Subthreshold LIF leak + integration
            v_r[act_r] += (-(v_r[act_r] - self.v_rest) + i_r[act_r]) * (self.dt / self.tau_m) + xi_r[act_r]
            v_l[act_l] += (-(v_l[act_l] - self.v_rest) + i_l[act_l]) * (self.dt / self.tau_m) + xi_l[act_l]
            v_p2[act_p2] += (-(v_p2[act_p2] - self.v_rest) + i_p2[act_p2]) * (self.dt / self.tau_m) + xi_p2[act_p2]

            # Spike detection & reset
            spiked_r = v_r >= self.v_thresh
            spiked_l = v_l >= self.v_thresh
            spiked_p2 = v_p2 >= self.v_thresh

            spikes_r_count += int(np.sum(spiked_r))
            spikes_l_count += int(np.sum(spiked_l))
            spikes_p2_count += int(np.sum(spiked_p2))

            v_r[spiked_r] = self.v_reset
            v_l[spiked_l] = self.v_reset
            v_p2[spiked_p2] = self.v_reset

            ref_r[spiked_r] = self.t_refractory
            ref_l[spiked_l] = self.t_refractory
            ref_p2[spiked_p2] = self.t_refractory

            # Decrement refractory timers
            ref_r[ref_r > 0] -= self.dt
            ref_l[ref_l > 0] -= self.dt
            ref_p2[ref_p2 > 0] -= self.dt

        # Total population spike rates (Hz = spikes per second across population)
        rate_r = spikes_r_count / duration_sec
        rate_l = spikes_l_count / duration_sec
        rate_p2 = spikes_p2_count / duration_sec
        steering_spike_rate = (spikes_r_count - spikes_l_count) / duration_sec

        return {
            "spikes_r": spikes_r_count,
            "spikes_l": spikes_l_count,
            "spikes_p2": spikes_p2_count,
            "rate_r_hz": rate_r,
            "rate_l_hz": rate_l,
            "rate_p2_hz": rate_p2,
            "steering_rate_hz": steering_spike_rate,
            "duration_sec": duration_sec
        }


# =====================================================================
# RATE-VS-SPIKE EQUIVALENCE TEST (T3 Acceptance)
# =====================================================================
def run_rate_vs_spike_equivalence_test():
    """
    Tests equivalence between the published continuous rate model (T2)
    and the spiking LIF implementation (T3).
    """
    from Source.Model.m1_pfl_published import PublishedPFLModel

    rate_model = PublishedPFLModel()
    lif_model = SpikingPFLModel(noise_std=0.01, seed=42)

    test_angles_deg = np.linspace(-180.0, 180.0, 37)  # Every 10 degrees
    rate_steering = []
    spike_steering = []
    rate_p2 = []
    spike_p2 = []

    rng = np.random.RandomState(42)

    for deg in test_angles_deg:
        rad = math.radians(deg)
        r_resp = rate_model.evaluate_angular_response(rad, 0.0)
        s_resp = lif_model.simulate_lif_segment(rad, 0.0, duration_sec=0.2, rng=rng)

        rate_steering.append(r_resp["steering_command"])
        spike_steering.append(s_resp["steering_rate_hz"])
        rate_p2.append(r_resp["r_pfl2"])
        spike_p2.append(s_resp["rate_p2_hz"])

    r_steer = np.corrcoef(rate_steering, spike_steering)[0, 1]
    r_pfl2 = np.corrcoef(rate_p2, spike_p2)[0, 1]

    print(f"Rate-vs-Spike Pearson r (Steering Command): r = {r_steer:.4f}")
    print(f"Rate-vs-Spike Pearson r (PFL2 Anti-Goal Activity): r = {r_pfl2:.4f}")

    assert r_steer > 0.98, f"Equivalence test failed: r_steer={r_steer:.4f} < 0.98"
    assert r_pfl2 > 0.98, f"Equivalence test failed: r_pfl2={r_pfl2:.4f} < 0.98"

    print("ALL T3 RATE-VS-SPIKE EQUIVALENCE TESTS PASSED! SNN matches published rate model.")
    return True


if __name__ == "__main__":
    print("Running T3 Spiking LIF implementation unit tests...")
    run_rate_vs_spike_equivalence_test()
