"""
Regression Test for M1-v0
Ensures that moving parameters to the parameter registry does not alter
numerical outputs of the baseline M1-v0 model.
"""

import math
import sys
from pathlib import Path
import numpy as np

# Ensure Source is on sys.path
_repo_root = Path(__file__).resolve().parent.parent
if str(_repo_root) not in sys.path:
    sys.path.insert(0, str(_repo_root))

from Source.Model.m1_v0_cx_steering import CXSteeringSNN as CX_v0
from Source.Model.config import get_m1_default_values


def test_m1_v0_regression():
    print("Testing M1-v0 regression...")
    params = get_m1_default_values()

    model_default = CX_v0(seed=42)
    model_from_cfg = CX_v0(
        num_columns=int(params["num_columns"]),
        phase_offset_deg=float(params["phase_offset_deg"]),
        tau_m=float(params["tau_m"]),
        v_thresh=float(params["v_thresh"]),
        noise_std=float(params["noise_std"]),
        seed=42,
        alpha_pfl2=float(params["alpha_pfl2"])
    )

    test_cases = [
        (0.0, 45.0, 2.0),
        (90.0, 180.0, 5.0),
        (350.0, 10.0, 1.5),
        (180.0, 0.0, 3.0),
        (270.0, 270.0, 4.0)
    ]

    for heading, goal, dur in test_cases:
        res1 = model_default.simulate_segment(heading, goal, dur)
        res2 = model_from_cfg.simulate_segment(heading, goal, dur)

        assert math.isclose(res1["mean_steering"], res2["mean_steering"], rel_tol=1e-9), (
            f"Regression failed for ({heading}, {goal}): {res1['mean_steering']} != {res2['mean_steering']}"
        )
        assert math.isclose(res1["mean_abs_steering"], res2["mean_abs_steering"], rel_tol=1e-9), (
            f"Regression failed for abs_steering: {res1['mean_abs_steering']} != {res2['mean_abs_steering']}"
        )

    print("ALL M1-v0 REGRESSION TESTS PASSED! Numerical outputs are strictly identical.")


if __name__ == "__main__":
    test_m1_v0_regression()
