"""
Dynamic Ring-Attractor Heading Integration Model (Task T5)
Drosophila-Inspired Sustainable Route Selection Project

Biological Basis:
- E-PG compass neurons (Ellipsoid Body / Protocerebral Bridge): Maintain a localized heading bump.
- P-EN1 angular velocity neurons: Shift the heading bump clockwise or counter-clockwise
  proportional to rotational yaw velocity [Turner-Evans et al. 2017, 2020; Green et al. 2017].
- Delta7 neurons: Cross-columnar GABAergic inhibition stabilizing single-bump attractor dynamics.

Variants:
- H0: Static heading (clamped to segment road bearing, as in M1-v0).
- H1: Dynamic ring attractor integrating yaw velocity with persistent bump memory and noise drift.
"""

import math
from typing import Dict, Any, Tuple, Optional, List
import numpy as np


class RingAttractorHeading:
    """
    Ring attractor model implementing E-PG bump persistence and
    P-EN angular velocity phase-shift integration.
    """

    def __init__(
        self,
        num_columns: int = 16,
        kappa: float = 2.0,                  # [assumption: bump sharpness]
        gain: float = 1.0,                   # [assumption: angular velocity integration gain]
        drift_noise_std: float = 0.02,       # [assumption: drift noise per second]
        seed: Optional[int] = 42
    ):
        self.num_columns = num_columns
        self.kappa = kappa
        self.gain = gain
        self.drift_noise_std = drift_noise_std
        self.seed = seed
        self.column_angles = np.linspace(0, 2 * np.pi, num_columns, endpoint=False)

        self.current_heading_rad = 0.0

    def set_heading(self, heading_rad: float):
        """Instantaneously initialize or clamp heading (H0 behavior)."""
        self.current_heading_rad = heading_rad % (2 * np.pi)

    def get_bump(self) -> np.ndarray:
        """
        Generate stabilized E-PG activity bump across the 16 columns
        reflecting current internal heading (Delta7 stabilization abstraction).
        """
        diff = np.cos(self.column_angles - self.current_heading_rad)
        bump = np.maximum(0.0, diff) ** self.kappa
        norm = np.sum(bump)
        return bump / norm if norm > 0 else bump

    def step_angular_velocity(
        self,
        omega_rad_per_sec: float,
        dt: float,
        rng: Optional[np.random.RandomState] = None
    ) -> float:
        """
        Advance internal heading by integrating yaw velocity via P-EN shift:
        d(theta) = gain * omega * dt + noise * sqrt(dt)
        """
        local_rng = rng if rng is not None else np.random.RandomState(self.seed)
        noise = local_rng.normal(0, self.drift_noise_std * math.sqrt(dt)) if self.drift_noise_std > 0 else 0.0

        d_theta = self.gain * omega_rad_per_sec * dt + noise
        self.current_heading_rad = (self.current_heading_rad + d_theta) % (2 * np.pi)
        return self.current_heading_rad

    def integrate_trajectory(
        self,
        initial_heading_rad: float,
        segment_headings_rad: List[float],
        segment_durations_sec: List[float],
        dt: float = 0.05,
        rng: Optional[np.random.RandomState] = None
    ) -> List[float]:
        """
        Simulate H1 dynamic heading tracking along a multi-segment route.
        Calculates angular velocity from bearing differences between consecutive segments.
        """
        self.set_heading(initial_heading_rad)
        history = [self.current_heading_rad]

        prev_heading = initial_heading_rad
        for target_heading, duration in zip(segment_headings_rad, segment_durations_sec):
            if duration <= 0:
                duration = dt
            n_steps = max(1, int(round(duration / dt)))

            # Angular difference with proper [-pi, +pi] wrap-around
            d_angle = (target_heading - prev_heading + np.pi) % (2 * np.pi) - np.pi
            omega = d_angle / duration

            for _ in range(n_steps):
                th = self.step_angular_velocity(omega, dt, rng=rng)
                history.append(th)

            prev_heading = target_heading

        return history


# =====================================================================
# UNIT TESTS FOR RING ATTRACTOR (T5 Acceptance)
# =====================================================================
def run_t5_ring_attractor_tests():
    print("Testing Dynamic Ring Attractor (Task T5)...")

    # 1. Bump tracks constant rotation
    model_rot = RingAttractorHeading(gain=1.0, drift_noise_std=0.0)
    model_rot.set_heading(0.0)
    omega = math.radians(45.0)  # 45 deg/sec
    dt = 0.01
    for _ in range(100):  # 1 second total -> should advance 45 deg
        model_rot.step_angular_velocity(omega, dt)

    final_deg = math.degrees(model_rot.current_heading_rad)
    assert math.isclose(final_deg, 45.0, abs_tol=1e-3), f"Rotation tracking failed: expected 45.0 deg, got {final_deg:.2f}"
    print(f"Test 1 Passed: Constant rotation tracks perfectly (0 -> {final_deg:.2f} deg).")

    # 2. Bump persists with no input (omega = 0)
    model_pers = RingAttractorHeading(gain=1.0, drift_noise_std=0.0)
    model_pers.set_heading(math.radians(123.45))
    for _ in range(500):
        model_pers.step_angular_velocity(0.0, dt)

    pers_deg = math.degrees(model_pers.current_heading_rad)
    assert math.isclose(pers_deg, 123.45, abs_tol=1e-5), f"Persistence failed: {pers_deg} != 123.45"
    print(f"Test 2 Passed: Bump persists with zero input ({pers_deg:.2f} deg).")

    # 3. Drift grows with noise
    drifts = []
    rng = np.random.RandomState(42)
    for _ in range(50):
        m_noise = RingAttractorHeading(drift_noise_std=0.1, seed=None)
        m_noise.set_heading(0.0)
        for _ in range(200):  # 2 seconds of noise
            m_noise.step_angular_velocity(0.0, dt, rng=rng)
        err = (m_noise.current_heading_rad + np.pi) % (2 * np.pi) - np.pi
        drifts.append(err)

    var_drift = np.var(drifts)
    assert var_drift > 0.001, f"Drift test failed: variance too low ({var_drift})"
    print(f"Test 3 Passed: Noise diffusion drift confirmed (std={math.sqrt(var_drift):.4f} rad over 2s).")

    print("ALL T5 RING ATTRACTOR TESTS PASSED!")
    return True


if __name__ == "__main__":
    run_t5_ring_attractor_tests()
