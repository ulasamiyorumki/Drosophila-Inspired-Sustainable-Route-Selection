"""
Faithful Reimplementation of Published Drosophila PFL3/PFL2 Steering Model
Drosophila-Inspired Sustainable Route Selection Project

References:
- Westeinde EA, et al. (2024). "Transforming a head direction signal into a goal-oriented steering command."
  Nature 627:832–839. doi: 10.1038/s41586-024-07039-2
  [Key locations: Fig. 2 (PFL3 phase shifts), Fig. 5-6 (PFL2 anti-goal tuning and false nulling), Methods: Model of PFL3/PFL2 steering]
- Mussells Pires P, et al. (2024). "Converting an allocentric goal into an egocentric steering signal."
  Nature 627:840–848. doi: 10.1038/s41586-023-07006-3
  [Key locations: Fig. 1-3 (FC2 goal representation and PFL3 conjunction), Methods: Sinusoidal tuning model]

Model Equations [Westeinde et al. 2024 Methods & Mussells Pires et al. 2024 Methods]:
1. Column Discretization:
   phi_j = 2 * pi * j / N_col  for j in {0, ..., N_col - 1}  [assumption: N_col = 16]
2. E-PG Head Direction Input (PB glomeruli):
   EPG_R(phi_j; theta) = max(0, cos(phi_j - (theta + Delta_phi)))
   EPG_L(phi_j; theta) = max(0, cos(phi_j - (theta - Delta_phi)))
   where Delta_phi = pi / 4 [assumption: discrete phase shift matching anatomical hemispheric offset]
3. FC2 Allocentric Goal Input (FB columns):
   FC2(phi_j; g) = max(0, cos(phi_j - g))
4. PFL3 Population Activity (synaptic coincidence / conjunction in FB):
   r_PFL3_R(theta, g) = sum_j EPG_R(phi_j; theta) * FC2(phi_j; g)
   r_PFL3_L(theta, g) = sum_j EPG_L(phi_j; theta) * FC2(phi_j; g)
5. Steering Command (LAL motor descending drive, Westeinde 2024 Eq. 1):
   s(theta, g) = r_PFL3_R(theta, g) - r_PFL3_L(theta, g)
   (s > 0: steer right; s < 0: steer left; s = 0: no turning)
6. PFL2 Population Activity (Westeinde 2024 Fig. 5, anti-goal peak):
   FC2_antigoal(phi_j; g) = max(0, cos(phi_j - (g + pi)))
   EPG_center(phi_j; theta) = max(0, cos(phi_j - theta))
   r_PFL2(theta, g) = sum_j EPG_center(phi_j; theta) * FC2_antigoal(phi_j; g)
"""

import math
from pathlib import Path
from typing import Dict, Any, Tuple, Optional
import numpy as np
import pandas as pd


class PublishedPFLModel:
    """
    Direct implementation of the PFL3/PFL2 steering circuit model
    from Westeinde et al. 2024 and Mussells Pires et al. 2024.
    """

    def __init__(
        self,
        num_columns: int = 16,
        phase_offset_rad: float = math.pi / 4.0,  # 45 degrees
        tau_m: float = 0.02,                      # 20 ms
        noise_std: float = 0.0,
        seed: Optional[int] = 42
    ):
        self.num_columns = num_columns
        self.phase_offset_rad = phase_offset_rad
        self.tau_m = tau_m
        self.noise_std = noise_std
        self.seed = seed
        self.column_angles = np.linspace(0, 2 * np.pi, num_columns, endpoint=False)

    def evaluate_angular_response(self, heading_rad: float, goal_rad: float = 0.0) -> Dict[str, float]:
        """
        Evaluate instantaneous population responses of PFL3-R, PFL3-L, PFL2,
        steering command (R-L), and total PFL3 (R+L).
        """
        # E-PG heading bumps with phase shifts (Westeinde 2024 Fig. 2)
        epg_r = np.maximum(0.0, np.cos(self.column_angles - (heading_rad + self.phase_offset_rad)))
        epg_l = np.maximum(0.0, np.cos(self.column_angles - (heading_rad - self.phase_offset_rad)))
        epg_c = np.maximum(0.0, np.cos(self.column_angles - heading_rad))

        # FC2 goal bumps in FB (Mussells Pires 2024 Fig. 1)
        fc2 = np.maximum(0.0, np.cos(self.column_angles - goal_rad))
        fc2_anti = np.maximum(0.0, np.cos(self.column_angles - (goal_rad + np.pi)))

        # Population activities via coincidence summation across columns
        r_pfl3_r = float(np.sum(epg_r * fc2))
        r_pfl3_l = float(np.sum(epg_l * fc2))
        r_pfl2 = float(np.sum(epg_c * fc2_anti))

        steering_command = r_pfl3_r - r_pfl3_l
        total_pfl3 = r_pfl3_r + r_pfl3_l

        return {
            "r_pfl3_r": r_pfl3_r,
            "r_pfl3_l": r_pfl3_l,
            "r_pfl2": r_pfl2,
            "steering_command": steering_command,
            "total_pfl3": total_pfl3
        }

    def generate_tuning_curves(self, num_points: int = 361) -> pd.DataFrame:
        """
        Generate population tuning curves across full [-180 deg, +180 deg] directional error.
        Error = Heading - Goal (with Goal = 0).
        """
        errors_deg = np.linspace(-180.0, 180.0, num_points)
        records = []

        for err_deg in errors_deg:
            err_rad = math.radians(err_deg)
            resp = self.evaluate_angular_response(heading_rad=err_rad, goal_rad=0.0)
            records.append({
                "directional_error_deg": round(err_deg, 2),
                "directional_error_rad": round(err_rad, 4),
                "pfl3_r_activity": round(resp["r_pfl3_r"], 4),
                "pfl3_l_activity": round(resp["r_pfl3_l"], 4),
                "steering_command_R_minus_L": round(resp["steering_command"], 4),
                "pfl2_activity": round(resp["r_pfl2"], 4),
                "total_pfl3_activity": round(resp["total_pfl3"], 4)
            })

        return pd.DataFrame(records)


def export_published_model_curves_and_plots(output_dir: Path) -> Tuple[Path, Path]:
    """Generate and export CSV table and PNG visualization of published model curves."""
    output_dir.mkdir(parents=True, exist_ok=True)
    model = PublishedPFLModel()
    df = model.generate_tuning_curves()

    csv_path = output_dir / "pfl_tuning_curves.csv"
    png_path = output_dir / "pfl_tuning_curves.png"

    df.to_csv(csv_path, index=False, encoding="utf-8-sig")

    # Generate matplotlib plot
    import matplotlib.pyplot as plt

    fig, axes = plt.subplots(2, 2, figsize=(12, 9), dpi=300)
    plt.subplots_adjust(hspace=0.35, wspace=0.3)

    x = df["directional_error_deg"]

    # 1. PFL3-R and PFL3-L
    ax1 = axes[0, 0]
    ax1.plot(x, df["pfl3_r_activity"], "r-", label="PFL3-Right (drive right turn)", linewidth=2)
    ax1.plot(x, df["pfl3_l_activity"], "b--", label="PFL3-Left (drive left turn)", linewidth=2)
    ax1.axvline(0, color="gray", linestyle=":", alpha=0.7)
    ax1.set_title("A. PFL3 Hemispheric Tuning (Westeinde 2024 Fig. 2)", fontsize=11, fontweight="bold")
    ax1.set_xlabel("Directional Error: Heading - Goal (deg)")
    ax1.set_ylabel("Population Activity")
    ax1.legend(loc="upper right", fontsize=9)
    ax1.grid(True, alpha=0.3)

    # 2. Steering Command (R - L) and False Nulling
    ax2 = axes[0, 1]
    ax2.plot(x, df["steering_command_R_minus_L"], "k-", linewidth=2.5, label="Steering Command (R - L)")
    ax2.axhline(0, color="gray", linestyle="-", alpha=0.5)
    ax2.axvline(0, color="green", linestyle=":", label="Goal (0°: null)")
    ax2.axvline(180, color="purple", linestyle=":", label="Anti-Goal (180°: false null)")
    ax2.axvline(-180, color="purple", linestyle=":")
    ax2.set_title("B. Steering Command & False Nulling (Westeinde 2024)", fontsize=11, fontweight="bold")
    ax2.set_xlabel("Directional Error (deg)")
    ax2.set_ylabel("Steering Drive (R - L)")
    ax2.legend(loc="upper right", fontsize=9)
    ax2.grid(True, alpha=0.3)

    # 3. PFL2 Anti-Goal Activity
    ax3 = axes[1, 0]
    ax3.plot(x, df["pfl2_activity"], color="darkorange", linewidth=2, label="PFL2 (Anti-goal tuning)")
    ax3.axvline(0, color="gray", linestyle=":", alpha=0.7)
    ax3.set_title("C. PFL2 Population Tuning (Westeinde 2024 Fig. 5-6)", fontsize=11, fontweight="bold")
    ax3.set_xlabel("Directional Error (deg)")
    ax3.set_ylabel("PFL2 Activity")
    ax3.legend(loc="upper center", fontsize=9)
    ax3.grid(True, alpha=0.3)

    # 4. Total PFL3 Activity
    ax4 = axes[1, 1]
    ax4.plot(x, df["total_pfl3_activity"], color="teal", linewidth=2, label="Total PFL3 (R + L)")
    ax4.axvline(0, color="gray", linestyle=":", alpha=0.7)
    ax4.set_title("D. Total PFL3 Population Activity (Goal Alignment)", fontsize=11, fontweight="bold")
    ax4.set_xlabel("Directional Error (deg)")
    ax4.set_ylabel("Total Activity (R + L)")
    ax4.legend(loc="upper right", fontsize=9)
    ax4.grid(True, alpha=0.3)

    plt.suptitle("Qualitative Reproduction of Published Drosophila PFL3/PFL2 Tuning Curves\n(Westeinde et al. 2024; Mussells Pires et al. 2024)", fontsize=13, fontweight="bold")
    plt.savefig(png_path, bbox_inches="tight")
    plt.close()

    return csv_path, png_path


# =====================================================================
# UNIT TESTS FOR PUBLISHED QUALITATIVE PROPERTIES (T2 Acceptance)
# =====================================================================
def run_t2_qualitative_unit_tests() -> bool:
    """
    Verifies that the model faithfully reproduces the published qualitative properties:
    1. PFL3-R peak when oriented to the left of the goal (negative error) -> drives rightward steering (s > 0).
    2. PFL3-L mirror: peak when oriented to the right of the goal (positive error) -> drives leftward steering (s < 0).
    3. Steering (R - L) is approximately zero at the goal (0 deg) and at the anti-goal (+/-180 deg) [false nulling].
    4. PFL2 is highest when oriented away from the goal (+/-180 deg).
    5. Total PFL3 is highest around the goal (0 deg).
    """
    model = PublishedPFLModel()
    df = model.generate_tuning_curves(num_points=361)

    errs = df["directional_error_deg"].values
    r_act = df["pfl3_r_activity"].values
    l_act = df["pfl3_l_activity"].values
    steer = df["steering_command_R_minus_L"].values
    pfl2 = df["pfl2_activity"].values
    tot_pfl3 = df["total_pfl3_activity"].values

    # 1. PFL3-R peak at negative error
    peak_r_err = errs[np.argmax(r_act)]
    assert peak_r_err < 0, f"Property 1 Failed: Expected PFL3-R peak at negative error (left of goal), got {peak_r_err} deg"

    # 2. PFL3-L peak at positive error (mirror)
    peak_l_err = errs[np.argmax(l_act)]
    assert peak_l_err > 0, f"Property 2 Failed: Expected PFL3-L peak at positive error (right of goal), got {peak_l_err} deg"
    assert math.isclose(abs(peak_r_err), abs(peak_l_err), abs_tol=1.0), f"Property 2 Failed: Asymmetry in peaks: {peak_r_err} vs {peak_l_err}"

    # 3. False nulling: steering near zero at 0 deg and +/-180 deg
    idx_0 = np.argmin(np.abs(errs - 0.0))
    idx_180 = np.argmin(np.abs(errs - 180.0))
    idx_m180 = np.argmin(np.abs(errs - (-180.0)))

    assert math.isclose(steer[idx_0], 0.0, abs_tol=1e-4), f"Property 3 Failed: Steering at goal (0 deg) is not zero: {steer[idx_0]}"
    assert math.isclose(steer[idx_180], 0.0, abs_tol=1e-4), f"Property 3 Failed: Steering at anti-goal (180 deg) is not zero: {steer[idx_180]}"
    assert math.isclose(steer[idx_m180], 0.0, abs_tol=1e-4), f"Property 3 Failed: Steering at anti-goal (-180 deg) is not zero: {steer[idx_m180]}"

    # Peak steering must be positive when oriented to the left (negative error) to steer right
    idx_neg_45 = np.argmin(np.abs(errs - (-45.0)))
    assert steer[idx_neg_45] > 0, f"Property 1/3 Failed: Expected s > 0 at error -45 deg, got {steer[idx_neg_45]}"

    # 4. PFL2 highest at anti-goal (+/-180 deg)
    peak_pfl2_err = abs(errs[np.argmax(pfl2)])
    assert math.isclose(peak_pfl2_err, 180.0, abs_tol=2.0), f"Property 4 Failed: Expected PFL2 peak near +/-180 deg, got {peak_pfl2_err} deg"

    # 5. Total PFL3 highest around goal (0 deg)
    peak_tot_err = abs(errs[np.argmax(tot_pfl3)])
    assert peak_tot_err <= 15.0, f"Property 5 Failed: Expected Total PFL3 peak near 0 deg, got {peak_tot_err} deg"

    print("ALL T2 QUALITATIVE BIOLOGICAL UNIT TESTS PASSED!")
    return True


if __name__ == "__main__":
    out_dir = Path(__file__).resolve().parent.parent.parent / "Dokümanlar" / "Davranış Temeli Çalışmaları"
    print("Running T2 Published PFL Model unit tests...")
    run_t2_qualitative_unit_tests()
    print("Exporting curves and plots for biology team...")
    csv_file, png_file = export_published_model_curves_and_plots(out_dir)
    print(f"Saved CSV: {csv_file}")
    print(f"Saved PNG: {png_file}")
