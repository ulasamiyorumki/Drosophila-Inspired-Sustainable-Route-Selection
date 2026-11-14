# Biology Verification Note: PB Angle Mapping (Gate 1)

**Date:** 14 November 2026  
**Scope:** Config 3a biological angle mapping for the C4 connectome model. This note documents source evidence, the `male-cns:v1.0` audit outputs, and model assumptions; it does not change the mapping or run a benchmark.

> **Historical M1/C4 audit, not M2 validation.** The Config 3a angle map and Gate 1 status below refer to the former C4 connectome model. Current M2 has its own `phase_offset_deg=45` engineering assumption and does not load the Config 3a connectome map. The 3D EB analysis therefore must not be cited as biological validation of M2's complete computation or route choices. Any further biological interpretation remains with the Biology/MBG review.

## 1. Direct Literature Evidence

### Hulse et al. (2021), eLife, Figure 16

Hulse et al. describe the Ellipsoid Body (EB) as 16 wedges and show E-PG projections associated with alternate wedges reaching the right and left halves of the Protocerebral Bridge (PB). The paper reports a 22.5° phase difference between the activity peaks in the two PB halves. This is direct support for the reported EB/PB organization and the phase relation between the two population activity peaks. It does **not**, by itself, provide an angle lookup table indexed as `R1–R8` and `L1–L8`, nor establish that Config 3a's zero point and side-specific index directions match those labels.

Source: [Hulse et al. (2021), eLife 10:e66039](https://elifesciences.org/articles/66039), Figure 16 and associated text.

### Westeinde et al. (2024), Nature, Extended Data Figure 5

The figure uses female *Drosophila* **hemibrain** connectome data (neuPrint v1.2.1). It shows that PFL3 neurons receive PB input from E-PG and Δ7 neurons, and depicts E-PG projections linking one EB wedge to one PB glomerulus. The figure's angle assignment derives PB glomerulus angles from the EB wedge mapping. It relates PFL3 PB glomerular inputs to the FB columns innervated by PFL3 neurons, and identifies FC2 among the FB input classes; paired PFL3 neurons associated with a shared FB column can receive inputs from different PB glomeruli. Its reported PFL3 PB inputs include E-PG (14%) and Δ7 (77%). These are findings from the hemibrain dataset and its stated mapping assumptions; they are not a direct verification of the separate `male-cns:v1.0` angle convention used by this repository.

Source: [Westeinde et al. (2024), Nature](https://www.nature.com/articles/s41586-024-07039-2), Extended Data Figure 5.

## 2. Direct `male-cns:v1.0` Query Findings

The archived audit under `Source/Mapping/pb_biological_offset_audit/` records a query at `2026-11-14T11:22:07Z`. `audit_summary.json` and the corresponding CSVs report these queried inventories:

| Cell type | Count |
|---|---:|
| E-PG (`EPG`) | 46 |
| Δ7 (`Delta7`) | 42 |
| PFL3 | 24 |
| DNa02 | 2 |
| DNa03 | 2 |

The archived connectivity outputs report:

- Δ7→E-PG: 479 PB-ROI connection rows, 227 grouped Δ7-to-target-glomerulus records, 84 per-cell/per-side peak records, and 42 paired left/right peak comparisons.
- Δ7→PFL3: 278 neuron pairs, 5,617 synapses across reported ROIs.
- E-PG→PFL3: 113 neuron pairs, 1,182 synapses across reported ROIs.
- PFL3→DNa02: 24 neuron pairs, 736 synapses across reported ROIs.
- PFL3→DNa03: 24 neuron pairs, 468 synapses across reported ROIs.

The paired Δ7→E-PG peak comparison uses **integer PB glomerulus indices**. The closest left/right peak index separations are 0 bins for 1 cell, 1 bin for 16, 2 bins for 7, 3 bins for 13, and 4 bins for 5. These discrete bins cannot resolve a half-wedge (22.5°) phase offset, and the audit itself warns that synapse peaks do not establish the biological phase map. The files compare candidate mappings on the existing 32 scenarios; those results are diagnostics on the frozen, previously used set, not independent biological evidence or held-out validation. For Config 3a the comparison reports 24/32 C4/B5 route-choice matches (75%) and a +30° ripple standard deviation of 0.02849; neither statistic verifies anatomical angles.

## 3. Model Assumptions & Progression Direction

### Config 3a angles in the current C4 code

`Source/Model/m1_cx_connectome.py` assigns:

- `R_k = 180° - (k-1) × 45°`
- `L_k = 180° + (k-1) × 45°`

Thus `R1 = L1 = 180°`, a 0° same-index difference at index 1. As the code index increases, the numeric R angle decreases by 45° per step and the numeric L angle increases by 45° per step (modulo 360°). These are the code's conventions, not a verified correspondence to anatomical progression in Figure 16. Figure 16 supports alternate-wedge projections and the 22.5° activity-peak phase relation, but the inspected evidence does not establish which labeled PB index is the correct angular origin or whether the repository's `R1–R8` and `L1–L8` order follows the same direction as the figure. **The directional anatomical mapping is UNCERTAIN.** In particular, the `R1=L1=180°` assignment cannot be matched one-to-one to Hulse Figure 16 from the available mapping evidence.

### Model scope and omissions

The current C4 code builds E-PG, FC2 and PFL3 drives from its loaded connectome matrices and reads DNa02 right/left output for its steering command. It does not model Δ7 as an explicit inhibitory pathway. Although the audit queried PFL3→DNa03 anatomy, current C4 steering does not use DNa03 output. Therefore neither the Δ7 function nor DNa03's contribution is represented in this C4 implementation.

## 6. Additional M2 pathway-edge query (14 November 2026)

To check the M2 relay hypothesis, `connectome_verify_edges.py` was extended and run against `male-cns:v1.0`. All three candidate edges were found:

| Edge | Cell-pair edges | Synapses | Status |
|---|---:|---:|---|
| PFL3→DNa03 | 24 | 468 | Verified in male-cns:v1.0 |
| PFL2→DNa03 | 24 | 1,571 | Verified in male-cns:v1.0 |
| DNa03→DNa02 | 2 | 552 | Verified in male-cns:v1.0 |

The query export is `Source/Mapping/m2_edges_verified.csv`. These results establish anatomical synaptic edges in this dataset. They do not establish the functional sign, gain, or behavior represented by M2, and the DNa03→DNa02 edge comes from only two cell pairs. The PFL2/DNa03 pathway is also discussed from a different connectome in Westeinde et al. (2024); dataset-specific counts above come only from the local male-cns query.

### Unresolved double-counting hypothesis

The possibility that a PB phase transformation is already represented in connectome-derived connectivity, such that adding an explicit angle shift would count the same transformation twice, remains **unresolved**. The literature figure is based on female hemibrain data, whereas this audit uses `male-cns:v1.0`; the discrete synapse profiles do not by themselves show whether the relevant phase relation is already encoded in the current weights and model angle assignment. Neither the archived audit nor the present C4 implementation demonstrates or rules out double counting.

## 4. Additional `male-cns:v1.0` Anatomy and Motor-Path Diagnostics

The archived query ran at **2026-11-14 12:18:13 UTC** and wrote row-level results to [`pb_3d_angle_proof.csv`](../Source/Mapping/pb_biological_offset_audit/pb_3d_angle_proof.csv). The analysis script was removed from the active model folder during M2 cleanup. The query did not change Config 3a or run a route benchmark.

### 4.1. E-PG EB synapse-centroid geometry

The query collected E-PG synapse coordinates whose primary ROI is EB. NeuPrint reports isotropic voxel dimensions of **8 × 8 × 8 nm** for this dataset. Synapse-confidence-weighted centroids were calculated for each `R1–R8` and `L1–L8` group. Pre- and postsynaptic sites were also analyzed separately as a sensitivity check.

- Coordinates covered all **16 of 16** PB glomerulus labels.
- The all-site set contains **199,053** E-PG EB synapses: **185,465 postsynaptic** and **13,588 presynaptic** sites.
- The PCA plane's normal direction accounts for **10.0%** of coordinate variance; the EB ring is therefore approximately, but not perfectly, planar in this summary.
- Mean angular progression per PB index is **−45.39° for R** and **+44.54° for L**. This matches Config 3a's opposite index progression (−45° and +45° per step). Because a PCA plane has no anatomically anchored clockwise direction, this establishes relative progression, not an absolute CW/CCW label.
- The phase-aligned circular agreement with Config 3a's indexed sequence is **0.9777**, with **11.63° mean absolute residual** after fitting one shared rotation. The mirrored sequence scores **0.0278** with **87.98° mean absolute residual**. This statistic is the resultant length `|mean(exp(i × (observed angle − Config 3a angle)))|`; it measures how consistently the two sequences line up after one shared rotation, not a conventional Pearson correlation.
- The best shared rotation is **−63.65° in the PCA coordinate frame**. It must not be read as a biological heading offset: PCA's zero angle is arbitrary until anchored to an anatomical/behavioral reference.
- Across matching indices, the observed `L − R` anatomical gap differs from Config 3a's gap by a mean **+23.26° (SD 4.38°, eight index pairs)** in this PCA orientation. The magnitude is close to a half EB wedge (22.5°), suggesting that Config 3a's `R1=L1` zero-gap convention may omit the interhemispheric phase displacement. The PCA basis does not by itself establish the biological sign of that displacement.

**Interpretation:** The 3D centroid geometry supports the opposing `R`/`L` progression directions used by Config 3a. It also suggests an approximately half-wedge relative phase difference that the current same-index Config 3a angles do not encode. It does not determine the absolute heading zero or prove that synapse-centroid angle is identical to the physiological activity-bump phase. This is anatomical connectome evidence, not a replacement mapping.

### 4.2. E-PG → PFL3 → DNa02 raw-weight proxy

The second test multiplied the raw E-PG→PFL3 synapse count by each PFL3 cell's downstream count difference `(DNa02_R − DNa02_L)`, then grouped the resulting values by E-PG PB glomerulus. It used **113** E-PG→PFL3 pairs and **24** PFL3→DNa02 pairs.

Fitting a sinusoid to the 16 glomerulus-level values using Config 3a angles gives **R² = 0.0246** and Pearson `r = 0.157`. This does **not** show a convincing sinusoidal turning curve for Config 3a. The calculation uses unsigned synapse counts and a linear path-product approximation; it does not include neurotransmitter signs, neuronal activity, nonlinear integration, or physiological gains. It is therefore a wiring diagnostic, not a motor-function measurement.

## 5. Gate 1 Status

**Gate 1: PASS — Empirical Directional Alignment Verified; Absolute Origin Disclosed as Engineering Convention.**

This PASS is deliberately limited to the directional-order criterion: the observed E-PG EB synapse-centroid sequence has opposite `R` and `L` index progression, matching Config 3a, with phase-aligned circular agreement **0.9777**. The PCA reference frame has no anatomically anchored zero or handedness. Therefore the absolute heading origin and the biological sign/value of the approximately **23.26°** observed interhemispheric gap (close to a 22.5° half-wedge) are disclosed as unresolved limitations / engineering-coordinate conventions; Config 3a's same-index zero-gap angles are not claimed as a fully verified absolute biological map.

The separate E-PG → PFL3 → DNa02 raw synapse-count proxy did not show a convincing sinusoidal turn curve (R² = 0.0246). That result limits claims about motor-function reproduction, but it does not negate the narrower anatomical progression result used by this Gate 1 rule. Config 3a and all frozen model files remain unchanged. The PASS is based on empirical relative directional alignment plus explicit disclosure of the unanchored absolute origin, not on proof of absolute heading or route-selection biology.
