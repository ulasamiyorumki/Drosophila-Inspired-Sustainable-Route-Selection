"""
Goal Memory Representation Module (Task T6)
Drosophila-Inspired Sustainable Route Selection Project

References:
- Mussells Pires et al. (2024). "Converting an allocentric goal into an egocentric steering signal."
  Nature 627:840–848. doi: 10.1038/s41586-023-07006-3 [FC2 allocentric goal memory]

Goal Modes:
- G0: Fixed Stored Goal (Allocentric compass bearing set once at origin and held fixed in FC2).
- G1: Segment-Dynamic Goal (Waypoint bearing recomputed from current segment to final destination).
"""

import math
from typing import Dict, Any, List, Optional
import numpy as np


class GoalMemory:
    """
    Allocentric goal representation module in Fan-shaped Body (FC2).
    """

    def __init__(self, mode: str = "G1", fixed_goal_deg: Optional[float] = None):
        """
        Args:
            mode: 'G0' (fixed stored goal) or 'G1' (segment-dynamic goal)
            fixed_goal_deg: Initial allocentric bearing in degrees (required for G0).
        """
        if mode not in ["G0", "G1"]:
            raise ValueError(f"Unknown goal mode: {mode}. Must be 'G0' or 'G1'.")
        self.mode = mode
        self.fixed_goal_deg = fixed_goal_deg

    def set_fixed_goal(self, goal_bearing_deg: float):
        """Set stored allocentric goal for G0 mode."""
        self.fixed_goal_deg = goal_bearing_deg % 360.0

    def get_goal_bearing_deg(self, segment_goal_deg: float) -> float:
        """
        Retrieve the goal bearing to feed into PFL3 circuit.
        In G0: returns fixed allocentric bearing.
        In G1: returns dynamic segment-to-destination bearing.
        """
        if self.mode == "G0":
            if self.fixed_goal_deg is None:
                raise ValueError("G0 mode requires fixed_goal_deg to be set.")
            return self.fixed_goal_deg
        else:
            return segment_goal_deg % 360.0


def test_t6_goal_memory() -> bool:
    """Unit test for T6 Goal Memory."""
    g0 = GoalMemory(mode="G0", fixed_goal_deg=45.0)
    assert g0.get_goal_bearing_deg(120.0) == 45.0, "G0 failed: should return fixed goal"
    assert g0.get_goal_bearing_deg(300.0) == 45.0, "G0 failed: should stay fixed"

    g1 = GoalMemory(mode="G1")
    assert g1.get_goal_bearing_deg(120.0) == 120.0, "G1 failed: should return dynamic goal"
    assert g1.get_goal_bearing_deg(300.0) == 300.0, "G1 failed: should update dynamically"

    print("ALL T6 GOAL MEMORY UNIT TESTS PASSED!")
    return True


if __name__ == "__main__":
    test_t6_goal_memory()
