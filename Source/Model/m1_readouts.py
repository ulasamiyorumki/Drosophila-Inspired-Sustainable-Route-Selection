"""
Steering Circuit Readout Rules Module (Task T7)
Drosophila-Inspired Sustainable Route Selection Project

References:
- Westeinde EA, et al. (2024). "Transforming a head direction signal into a goal-oriented steering command."
  Nature 627:832–839. doi: 10.1038/s41586-024-07039-2 [R_A steering command and R_C PFL2 modulation]

Readout Rules:
- R_A: Mean Steering Effort (|R - L| integrated over time or distance).
- R_B: Turn Congruence (Fraction of route where steering command matches road turn sign).
- R_C: Combined PFL3 goal alignment + PFL2 anti-goal penalty.
"""

import math
from typing import List, Dict, Any, Optional
import numpy as np


class CircuitReadouts:
    """
    Evaluates route scores under different biological readout schemes.
    """

    @staticmethod
    def readout_r_a_effort(
        steering_commands: List[float],
        durations: List[float],
        normalize_by: str = "time"  # 'time' or 'dist'
    ) -> float:
        """
        R_A: Cumulative steering effort.
        Effort = sum(|s_i| * w_i) / sum(w_i)
        """
        if not steering_commands or not durations:
            return 0.0
        tot_eff = sum(abs(s) * w for s, w in zip(steering_commands, durations))
        tot_w = sum(durations)
        return tot_eff / tot_w if tot_w > 0 else 0.0

    @staticmethod
    def readout_r_b_congruence(
        steering_commands: List[float],
        road_turns_deg: List[float],
        durations: List[float]
    ) -> float:
        """
        R_B: Congruence between steering command sign and road turn direction.
        Returns congruence ratio in [0, 1]. Higher is more congruent.
        """
        if not steering_commands or not road_turns_deg:
            return 0.0
        congruent_dur = 0.0
        total_dur = 0.0
        for s, turn, dur in zip(steering_commands, road_turns_deg, durations):
            if (s * turn) > 0 or (abs(turn) < 2.0 and abs(s) < 0.1):
                congruent_dur += dur
            total_dur += dur
        return congruent_dur / total_dur if total_dur > 0 else 0.0

    @staticmethod
    def readout_r_c_combined(
        steering_commands: List[float],
        pfl2_activities: List[float],
        durations: List[float],
        alpha_pfl2: float = 1.0
    ) -> float:
        """
        R_C: Combined steering effort + PFL2 anti-goal penalty.
        Score = sum((|s_i| + alpha * pfl2_i) * dur_i) / sum(dur_i)
        """
        if not steering_commands:
            return 0.0
        tot = sum((abs(s) + alpha_pfl2 * p2) * dur for s, p2, dur in zip(steering_commands, pfl2_activities, durations))
        tot_w = sum(durations)
        return tot / tot_w if tot_w > 0 else 0.0


def test_t7_readouts() -> bool:
    """Unit test for T7 Readouts."""
    s = [1.0, -1.0, 0.0]
    turns = [10.0, -20.0, 0.0]
    dur = [10.0, 10.0, 10.0]
    p2 = [0.1, 0.2, 0.5]

    # Test R_A
    eff = CircuitReadouts.readout_r_a_effort(s, dur)
    assert math.isclose(eff, (1.0*10 + 1.0*10 + 0.0*10)/30.0), "R_A effort calculation mismatch"

    # Test R_B
    cong = CircuitReadouts.readout_r_b_congruence(s, turns, dur)
    assert math.isclose(cong, 1.0), "R_B congruence calculation mismatch: should be 100% congruent"

    # Test R_C
    cost = CircuitReadouts.readout_r_c_combined(s, p2, dur, alpha_pfl2=1.0)
    expected = ( (1.0 + 0.1)*10 + (1.0 + 0.2)*10 + (0.0 + 0.5)*10 ) / 30.0
    assert math.isclose(cost, expected), "R_C combined cost calculation mismatch"

    print("ALL T7 CIRCUIT READOUTS UNIT TESTS PASSED!")
    return True


if __name__ == "__main__":
    test_t7_readouts()
