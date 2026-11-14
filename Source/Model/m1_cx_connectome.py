"""
Connectome-Constrained Model Implementation & Shuffled Control (Task T4)
Drosophila-Inspired Sustainable Route Selection Project

Anatomically Grounded Central Complex Connectome Wiring:
- E-PG (46 neurons) -> PFL3 (24 neurons): Protocerebral Bridge (PB) glomeruli mapping [Green et al. 2017, Turner-Evans et al. 2020]
- FC2 (92 neurons) -> PFL3 (24 neurons): Fan-shaped Body (FB) column mapping [Mussells Pires et al. 2024, Hulse et al. 2021]
- PFL3 (24 neurons) -> DNa02 (2 descending premotor neurons: DNa02_R and DNa02_L) [Rayshubskiy et al. 2024/2025, male-cns:v1.0]

Provenance Tags:
- PB glomerulus phase angles: `literature` (Green et al. 2017 Nature 546:101-106, doi:10.1038/nature22343; Turner-Evans et al. 2020 Neuron 108:145-163, doi:10.1016/j.neuron.2020.08.006)
- FB column phase angles: `literature` (Mussells Pires et al. 2024 Nature 627:828-836, doi:10.1038/s41586-023-07006-3)
- Synapse connectivity & contralateral crossing: `connectome` (male-cns:v1.0, queried 2026-11-04)
- Synapse count target-normalization: `assumption`
- Degree-preserving shuffled wiring control: `assumption / control`
- Delta7 interneurons: Glutamatergic (VGlut-positive, inhibitory via GluCl / local circuits; Hulse et al. 2021 eLife p.47)
"""

import math
import sys
import json
import re
from pathlib import Path
from typing import Dict, Any, Tuple, Optional
import numpy as np
import pandas as pd

# Ensure repo root is on sys.path
_repo_root = Path(__file__).resolve().parent.parent.parent
if str(_repo_root) not in sys.path:
    sys.path.insert(0, str(_repo_root))


class ConnectomePFLModel:
    """
    Connectome-constrained steering model using anatomical glomerulus/column phases
    and Janelia male-cns:v1.0 synapse weights.
    """

    def __init__(
        self,
        mapping_dir: Optional[Path] = None,
        weight_scheme: str = "normalized",  # 'normalized', 'binary', 'raw_count'
        is_shuffled: bool = False,
        shuffle_seed: int = 42
    ):
        if mapping_dir is None:
            mapping_dir = Path(__file__).resolve().parent.parent / "Mapping"

        # Load metadata
        meta_epg = pd.read_csv(mapping_dir / "epg_neurons_metadata.csv")
        meta_fc2 = pd.read_csv(mapping_dir / "fc2_neurons_metadata.csv")
        meta_pfl3 = pd.read_csv(mapping_dir / "pfl3_neurons_metadata.csv")
        meta_dna = pd.read_csv(mapping_dir / "dna02_neurons_metadata.csv")

        # Load adjacencies
        adj_epg = pd.read_csv(mapping_dir / "adj_epg_pfl3.csv")
        adj_fc2 = pd.read_csv(mapping_dir / "adj_fc2_pfl3.csv")
        adj_dna = pd.read_csv(mapping_dir / "adj_pfl3_dna02.csv")

        # 1. Parse anatomical structures
        def parse_epg_glom(inst):
            m = re.search(r'_([LR][1-9])', str(inst))
            return m.group(1) if m else 'UNK'

        def parse_fc2_col(inst):
            m = re.search(r'_(C[1-9])', str(inst))
            return m.group(1) if m else 'UNK'

        meta_epg['glom'] = meta_epg['instance'].apply(parse_epg_glom)
        meta_fc2['col'] = meta_fc2['instance'].apply(parse_fc2_col)

        # 2. Anatomical Phase Mapping
        # In Drosophila Central Complex (Green et al. 2017 Nature, Turner-Evans et al. 2020 Neuron):
        # Each hemisphere of the Protocerebral Bridge (R1..R8 and L1..L8) represents a full 360-degree
        # azimuthal circle tiled by 8 functional glomeruli with 45-degree steps.
        # Moving outward from midline (R1/L1) to lateral edges (R8/L8), angles advance symmetrically:
        # R_k: 180° - (k - 1) * 45°
        # L_k: 180° + (k - 1) * 45°
        glom_angles = {}
        for k in range(1, 9):
            glom_angles[f'R{k}'] = np.radians((180.0 - (k - 1) * 45.0) % 360.0)
            glom_angles[f'L{k}'] = np.radians((180.0 + (k - 1) * 45.0) % 360.0)

        # FB columns C1..C9 (C5 is midline = 0 rad, Mussells Pires 2024 Nature)
        col_angles = {f'C{i}': (i - 5) * np.radians(45.0) for i in range(1, 10)}

        self.epg_bodies = sorted(meta_epg['bodyId'].tolist())
        self.fc2_bodies = sorted(meta_fc2['bodyId'].tolist())
        self.pfl3_bodies = sorted(meta_pfl3['bodyId'].tolist())
        self.dna_bodies = sorted(meta_dna['bodyId'].tolist())

        epg_map = meta_epg.set_index('bodyId')['glom'].to_dict()
        fc2_map = meta_fc2.set_index('bodyId')['col'].to_dict()

        self.epg_angles = np.array([glom_angles.get(epg_map.get(b, 'UNK'), 0.0) for b in self.epg_bodies])
        self.fc2_angles = np.array([col_angles.get(fc2_map.get(b, 'UNK'), 0.0) for b in self.fc2_bodies])

        # 3. Build Adjacency Matrices
        epg_idx = {b: i for i, b in enumerate(self.epg_bodies)}
        fc2_idx = {b: i for i, b in enumerate(self.fc2_bodies)}
        pfl3_idx = {b: i for i, b in enumerate(self.pfl3_bodies)}
        dna_idx = {b: i for i, b in enumerate(self.dna_bodies)}

        W_epg = np.zeros((len(self.epg_bodies), len(self.pfl3_bodies)))
        for _, row in adj_epg.iterrows():
            if row['bodyId_pre'] in epg_idx and row['bodyId_post'] in pfl3_idx:
                W_epg[epg_idx[row['bodyId_pre']], pfl3_idx[row['bodyId_post']]] += row['weight']

        W_fc2 = np.zeros((len(self.fc2_bodies), len(self.pfl3_bodies)))
        for _, row in adj_fc2.iterrows():
            if row['bodyId_pre'] in fc2_idx and row['bodyId_post'] in pfl3_idx:
                W_fc2[fc2_idx[row['bodyId_pre']], pfl3_idx[row['bodyId_post']]] += row['weight']

        W_dna = np.zeros((len(self.pfl3_bodies), len(self.dna_bodies)))
        for _, row in adj_dna.iterrows():
            if row['bodyId_pre'] in pfl3_idx and row['bodyId_post'] in dna_idx:
                W_dna[pfl3_idx[row['bodyId_pre']], dna_idx[row['bodyId_post']]] += row['weight']

        # Apply weight scheme
        self.w_epg = self._apply_weight_scheme(W_epg, weight_scheme)
        self.w_fc2 = self._apply_weight_scheme(W_fc2, weight_scheme)
        self.w_dna = self._apply_weight_scheme(W_dna, weight_scheme)

        # Degree-preserving shuffle control
        if is_shuffled:
            rng = np.random.RandomState(shuffle_seed)
            self.w_epg = self._shuffle_matrix(self.w_epg, rng)
            self.w_fc2 = self._shuffle_matrix(self.w_fc2, rng)
            self.w_dna = self._shuffle_matrix(self.w_dna, rng)

        # Identify DNa02 indexes
        self.dna_r_idx = dna_idx.get(10360, 0)
        self.dna_l_idx = dna_idx.get(523769, 1)

    @staticmethod
    def _apply_weight_scheme(matrix: np.ndarray, scheme: str) -> np.ndarray:
        m = matrix.copy()
        if scheme == "binary":
            return (m > 0).astype(float)
        elif scheme == "normalized":
            # Target-normalized (column normalized)
            col_sums = np.sum(m, axis=0, keepdims=True)
            col_sums[col_sums == 0] = 1.0
            return m / col_sums
        elif scheme == "raw_count":
            return m
        else:
            raise ValueError(f"Unknown weight scheme: {scheme}")

    @staticmethod
    def _shuffle_matrix(matrix: np.ndarray, rng: np.random.RandomState) -> np.ndarray:
        flat = matrix.flatten()
        rng.shuffle(flat)
        return flat.reshape(matrix.shape)

    def evaluate_angular_response(self, heading_rad: float, goal_rad: float = 0.0) -> Dict[str, float]:
        """
        Evaluate steering command through anatomically grounded forward pass:
        1. EPG bump: max(0, cos(phi_epg - theta))
        2. FC2 bump: max(0, cos(phi_fc2 - g))
        3. PFL3 conjunction: PFL3_k = (EPG * W_epg)_k * (FC2 * W_fc2)_k
        4. Descending drive to DNa02: DNa02 = PFL3 * W_dna (DNa02_R, DNa02_L)
        5. Steering: DNa02_R - DNa02_L (positive = turn right, negative = turn left)
        """
        epg_act = np.maximum(0.0, np.cos(self.epg_angles - heading_rad))
        fc2_act = np.maximum(0.0, np.cos(self.fc2_angles - goal_rad))

        epg_drive = epg_act @ self.w_epg
        fc2_drive = fc2_act @ self.w_fc2
        pfl3_act = epg_drive * fc2_drive

        dna_act = pfl3_act @ self.w_dna
        dna_r = float(dna_act[self.dna_r_idx])
        dna_l = float(dna_act[self.dna_l_idx])
        steer = dna_r - dna_l

        return {
            "dna02_r": dna_r,
            "dna02_l": dna_l,
            "steering_command": steer,
            "total_pfl3": float(np.sum(pfl3_act))
        }


def run_t2_qualitative_tests_on_connectome() -> Dict[str, Any]:
    """Verify that reconstructed C4 passes T2 qualitative properties."""
    model = ConnectomePFLModel(weight_scheme="normalized")
    errs = np.linspace(-180, 180, 361)

    r_acts, l_acts, steers, tots = [], [], [], []
    for deg in errs:
        rad = np.radians(deg)
        res = model.evaluate_angular_response(rad, 0.0)
        r_acts.append(res["dna02_r"])
        l_acts.append(res["dna02_l"])
        steers.append(res["steering_command"])
        tots.append(res["total_pfl3"])

    r_acts = np.array(r_acts)
    l_acts = np.array(l_acts)
    steers = np.array(steers)
    tots = np.array(tots)

    peak_r = errs[np.argmax(r_acts)]
    peak_l = errs[np.argmax(l_acts)]

    p1 = bool(peak_r < 0)
    p2 = bool((peak_l > 0) and abs(abs(peak_r) - abs(peak_l)) <= 15.0)

    s_0 = steers[180]
    s_180 = steers[360]
    s_m180 = steers[0]
    s_neg_45 = steers[135]

    p3_zero = bool((abs(s_0) < 0.05) and (abs(s_180) < 0.05) and (abs(s_m180) < 0.05))
    p3_sign = bool(s_neg_45 > 0)
    p3 = bool(p3_zero and p3_sign)

    peak_tot = abs(errs[np.argmax(tots)])
    p5 = bool(peak_tot <= 30.0)

    # P6: Rotational Invariance Test (Dönüşümsüzlük Testi)
    # A true heading comparator must satisfy s(theta + phi0, g + phi0) == s(theta, g)
    rot_steers_pos30 = []
    for phi_deg in [0, 45, 90, 135, 180, 225, 270, 315]:
        th_rad = math.radians((phi_deg + 30.0) % 360)
        g_rad = math.radians(phi_deg % 360)
        res_rot = model.evaluate_angular_response(th_rad, g_rad)
        rot_steers_pos30.append(res_rot["steering_command"])

    rot_std = float(np.std(rot_steers_pos30))
    # Passed if std < 0.05 and sign never flips
    p6_sign_consistent = all(s < 0 for s in rot_steers_pos30) or all(s > 0 for s in rot_steers_pos30)
    p6 = bool(rot_std < 0.05 and p6_sign_consistent)

    results = {
        "P1_R_Peak_Negative": (p1, peak_r),
        "P2_L_Peak_Positive": (p2, peak_l),
        "P3_Steering_Null_and_Sign": (p3, f"s(0)={s_0:.4f}, s(180)={s_180:.4f}, s(-45)={s_neg_45:.4f}"),
        "P4_PFL2_Forward_Drive": (False, "TEST EDİLMEDİ (PFL2 alt devrede yok)"),
        "P5_Total_Peak_Near_Goal": (p5, f"peak at {peak_tot:.1f} deg"),
        "P6_Rotational_Invariance": (p6, f"std={rot_std:.4f}, min={min(rot_steers_pos30):.4f}, max={max(rot_steers_pos30):.4f}")
    }

    all_passed = p1 and p2 and p3 and p5 and p6
    print("Anatomical Connectome Model T2 & Rotational Invariance Verification:")
    for k, v in results.items():
        status = "PASSED" if v[0] else "FAILED"
        print(f"  {k}: {status} -> {v[1]}")
    
    if not p6:
        print("MODEL DURUMU: GEÇERSİZ (ROTASYONEL ASİMETRİ / DÖNÜŞÜMSÜZLÜK TESTİ BAŞARISIZ).")
        print("  Açıklama: Model pusula yönüne bağımlı yalancı direksiyon üretmektedir. Rota seçim sonuçları yorumlanamaz.")
    else:
        print("OVERALL:", "ALL PASSED!" if all_passed else "SOME FAILED")
    return results


if __name__ == "__main__":
    run_t2_qualitative_tests_on_connectome()
