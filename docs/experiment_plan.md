# Experiment Plan and Ablation Protocol

> **Archived M1 experiment plan — not the current M2 protocol.** This 4 Nov 2026 plan specifies M1 variants (C1–C7), a now-removed scenario set, and noise/ablation tests. It is retained as a historical preregistration record and must not be treated as instructions to run the current M2 model. Current M2 implementation and its previously reported exploratory analyses are summarized in [`nine_class_snn_review_2026-11-14.md`](nine_class_snn_review_2026-11-14.md) and [`m2_version_history_and_sensitivity.md`](m2_version_history_and_sensitivity.md). Any future M2 evaluation requires a separate protocol fixed before a new unseen cohort is inspected.

**Project:** Drosophila-Inspired Sustainable Route Selection  
**Document ID:** `docs/experiment_plan.md`  
**Date:** 2026-11-04  
**Author:** Computational Engineering Pair  
**Governance:** Fixed prior to benchmark execution per Ground Rule #2.

---

## 1. Research Objectives & Success Criteria

1. **Faithful Circuit Dynamics:** Test whether adding published circuit features (dynamic ring attractor $H_1$, fixed stored goal $G_0$, connectome-constrained synapse weights $W_{\text{conn}}$, and PFL2 anti-goal modulation $P_1$) causes the circuit's route selection to diverge materially from the simple neuron-free geometric rule $B_5$.
2. **Attribution via Controls:** Test whether any divergence depends on authentic biological architecture (by comparing against degree-preserving shuffled wiring controls $W_{\text{shuf}}$ and neuron-free turning baselines $B_6, B_7, B_8$).
3. **Acceptance Criterion:** A finding of "no material difference between $M_1$ and $B_5$" is considered a valid, rigorous, publication-grade finding, demonstrating that the biological circuit functionally computes heading-goal error minimization.

---

## 2. Experimental Factors & Levels

| Factor | Code | Levels | Biological Grounding & Description |
| :--- | :---: | :--- | :--- |
| **Heading Model** | **H** | **H0:** Static road bearing<br>**H1:** Dynamic ring attractor | **H0:** Clamped bearing per segment.<br>**H1:** P-EN1 angular velocity integration with E-PG bump persistence and drift [Turner-Evans 2017, 2020]. |
| **Goal Memory** | **G** | **G0:** Fixed stored goal<br>**G1:** Segment-dynamic goal | **G0:** Allocentric vector set at origin and held fixed in FC2 memory.<br>**G1:** Goal bearing recomputed from current waypoint to destination. |
| **Wiring Source** | **W** | **W_abs:** Abstract sinusoidal<br>**W_conn:** Male-CNS connectome<br>**W_shuf:** Shuffled control | **W_abs:** Symmetric 16-column $\pm 45^\circ$ phase shift [Westeinde 2024].<br>**W_conn:** Janelia male-cns:v1.0 target-normalized synapse counts.<br>**W_shuf:** Degree-preserving randomized null control (10 seeds). |
| **PFL2 Modulation** | **P** | **P0:** PFL2 Off<br>**P1:** PFL2 On | **P0:** Pure PFL3 directional error $|R - L|$.<br>**P1:** PFL2 anti-goal term included with fixed a priori $\alpha = 1.0$ [Westeinde 2024 Fig. 5]. |
| **Readout Rule** | **R** | **R_A:** Mean steering effort<br>**R_B:** Turn congruence<br>**R_C:** PFL3-total / PFL2 cost | **R_A:** Time-weighted and distance-weighted cumulative $|s(t)|$.<br>**R_B:** Fraction of segments where $s(t)$ direction agrees with road turn.<br>**R_C:** Combined PFL3 goal drive + PFL2 anti-goal penalty. |

---

## 3. Targeted Experimental Conditions (Non-Factorial Subset)

To avoid uninterpretable combinatorial explosion, we freeze the evaluation to **7 targeted biological conditions**:

1. **C1 (Baseline M1-v0):** $H_0 + G_1 + W_{\text{abs}} + P_0 + R_A$ (Original abstract formulation).
2. **C2 (Dynamic Attractor H1):** $H_1 + G_1 + W_{\text{abs}} + P_0 + R_A$ (Tests impact of yaw velocity integration and drift).
3. **C3 (Fixed Stored Goal G0):** $H_0 + G_0 + W_{\text{abs}} + P_0 + R_A$ (Tests impact of fixed allocentric reference, paired with $B_8$).
4. **C4 (Connectome Wiring):** $H_0 + G_1 + W_{\text{conn}} + P_0 + R_A$ (Tests actual connectome synapse weighting).
5. **C5 (Shuffled Control):** $H_0 + G_1 + W_{\text{shuf}} + P_0 + R_A$ (Null control: scrambled connectivity).
6. **C6 (PFL2 Compensated):** $H_0 + G_1 + W_{\text{abs}} + P_1 + R_A$ (Tests resolution of false-nulling on curvy routes).
7. **C7 (Congruence Readout):** $H_0 + G_1 + W_{\text{abs}} + P_0 + R_B$ (Tests segment-by-segment turning congruence).

---

## 4. Benchmark Scenario Dataset & Hygiene Rules (T10)

- **Scenario Cohort:** Strictly 32 validated origin-destination pairs across Turkey with great-circle straight-line distance $d_{\text{straight}} \ge 2.0\text{ km}$ ($3.45\text{ km} \le d_{\text{straight}} \le 46.58\text{ km}$).
- **Candidate Pruning:** Candidates with relative distance difference $<1\%$ AND duration difference $<1\%$ are merged/pruned to enforce genuinely distinct road corridors.
- **Stratification:**
  - **Trade-off Cohort ($N = 11$):** Scenarios where Shortest Path ($B_1$) conflicts with Fastest Path ($B_2$).
  - **No-Trade-off Cohort ($N = 21$):** Scenarios where $B_1 = B_2$.
  - **High-Detour Obstacle Flag:** Scenarios with max detour $I > 2.0$ (e.g. Izmir Bay perimeter, Bosphorus/Golden Horn bridges).

---

## 5. Evaluation Metrics & Comparative Baselines

1. **Conventional & Geometric Baselines:**
   - $B_1$: Shortest Path (min km)
   - $B_2$: Fastest Path (min travel time)
   - $B_4$: Uniform Random Choice (seeded)
   - $B_5$: Geometric Heading-Error Rule (segment-dynamic)
   - $B_6$: Min Total Absolute Turning ($\sum |\Delta\theta_i|$)
   - $B_7$: Min Turn Density ($\text{deg/km}$)
   - $B_8$: Fixed-Goal Heading Error (counterpart of G0)
2. **Reported Quantities:**
   - Exact scenario counts (e.g., $8/11$, $2/11$) and percentages.
   - Agreement rates with $B_1, B_2, B_5, B_6, B_7, B_8$.
   - Binary rate: "Is lowest effort route also lowest detour route?".
   - Selection consistency $K$ across noise levels $\sigma \in \{0.01, 0.05, 0.10, 0.20\}$.
   - Backward time ratio (% duration with heading error $> 90^\circ$).
