# Comprehensive Audit of Primary Model M1 (M1-v0)

**Project:** Drosophila-Inspired Sustainable Route Selection  
**Document ID:** `docs/m1_audit.md`  
**Date:** 2026-11-04  
**Audit Target:** `Source/Model/m1_cx_steering.py` (M1-v0)  
**Task:** T0 (Read-Only Audit)

---

## 1. Executive Summary & Core Verdict

| Dimension | Audit Finding | Biological Grounding | Action Required in T1–T3 |
| :--- | :--- | :--- | :--- |
| **Model Type** | **Continuous Leaky Integrator / Firing-Rate with Noise** | Non-spiking rate abstraction | Must be documented as non-spiking or upgraded to LIF in T3 |
| **Spike Generation** | **None** (`v_thresh` is defined in `__init__` but never evaluated in simulation loops) | Non-biological | Implement threshold + reset + refractory dynamics in T3 |
| **Input Signals** | Static heading and goal angles clamped per ORS segment | Non-dynamic | Implement ring-attractor heading integration in T5 |
| **Parameters** | 8 primary parameters, mostly engineering assumptions | 6 `assumption`, 2 `literature` (qualitative) | Centralise in parameter registry (T1) |

---

## 2. Spiking (LIF) vs. Rate Model Audit

### 2.1 Membrane Potential Evolution in `simulate_segment()`
```python
# Extracted from Source/Model/m1_cx_steering.py lines 135-144
dv_r = (-v_r + drive_r + noise_r) * (dt / self.tau_m)
dv_l = (-v_l + drive_l + noise_l) * (dt / self.tau_m)

v_r = max(0.0, v_r + dv_r)
v_l = max(0.0, v_l + dv_l)

s_t = v_r - v_l
```

### 2.2 Findings:
1. **No Spiking Threshold:** Although `v_thresh = 1.0` is passed to `__init__()`, it is **completely unused** in `simulate_segment()`. There is no condition of the form `if v >= v_thresh: emit_spike()`.
2. **No Reset Dynamics:** The membrane potential never resets to $v_{\text{reset}}$, nor is there a refractory period $\tau_{\text{ref}}$.
3. **Continuous Signal Subtraction:** The output $s(t) = v_r(t) - v_l(t)$ is directly the difference of two rectified, continuous subthreshold potentials (rates), smoothed by $\tau_m$.
4. **Verdict:** **`M1-v0` is strictly a continuous firing-rate leaky-integrator model with additive Gaussian noise. It is NOT a Spiking Neural Network.**

---

## 3. Parameter Inventory & Source Tagging

| Parameter Name | Value in Code | Code Scope | Tag | Source / Citation | Status & Remarks |
| :--- | :---: | :---: | :---: | :--- | :--- |
| `num_columns` | `16` | Configurable (`__init__`) | `assumption` | Discrete discretization of Ellipsoid Body (EB: 16 wedges) vs Protocerebral Bridge (PB: 18 glomeruli) | Unverified discrete choice; pending BIO2 formal mapping. |
| `phase_offset_deg` | `45.0` ($\pm \pi/4$) | Configurable (`__init__`) | `assumption` | Qualitative phase shift in Westeinde et al. 2024 & Mussells Pires et al. 2024 | Exact angular shift of $\pm 45^\circ$ is an engineering discretization; paper discusses anatomical shifts without discrete 45° specification. |
| `tau_m` | `0.02` ($20\text{ ms}$) | Configurable (`__init__`) | `assumption` | Typical insect neuron membrane time constant literature | Standard computational neuroscience default; not insect-calibrated. |
| `v_thresh` | `1.0` | Configurable (`__init__`) | `assumption` | None | **Dead code.** Never evaluated in simulation loop. |
| `noise_std` | `0.02` / `0.10` | Configurable (`__init__`) | `assumption` | None | Arbitrary Gaussian noise standard deviation. |
| `alpha_pfl2` | `1.5` | Configurable (`__init__`) | `assumption` | None (added post-hoc) | Weight of PFL2 anti-goal term; exploratory heuristic, not biologically tuned. |
| `dt` | `0.05` ($50\text{ ms}$) | Hard-coded default in method | `assumption` | None | Euler numerical integration time step. |
| `kappa` | `2.0` | Hard-coded default in `encode_bump` | `assumption` | von Mises concentration parameter | Modulates width of cosine bump. |
| `column_angles` | `linspace(0, 2pi, 16)` | Internal attribute | `assumption` | Regular circular topology | Uniform spacing of column preferences. |
| `coincidence_fn` | $\sum \max(0, \cos) \max(0, \cos)$ | Hard-coded in `compute_cx_inputs` | `literature` / `assumption` | Westeinde et al. 2024 (*Nature*) | Qualitative coincidence detection is biological; exact product of half-wave cosines is an engineering formulation. |

---

## 4. Input Feeding & Signal Transformations

### 4.1 Route Heading ($\theta_i$)
- **Source:** Extracted from OpenRouteService GeoJSON maneuvers (`step["heading_deg"]`).
- **Nature:** Represents the road bearing of each segment (e.g., $42.5^\circ$).
- **Feeding Mechanism:** Clamped as a constant static input for the entire duration of the segment. The E-PG bump does not rotate dynamically with yaw velocity; it is instantaneously set to $\theta_i$ at $t = 0$ of each segment.

### 4.2 Goal Bearing ($g_i$)
- **Source:** Computed from step start coordinate to final destination coordinate via great-circle Haversine formula (`step["goal_bearing_deg"]`).
- **Nature:** Allocentric bearing pointing from current vehicle position to destination.
- **Feeding Mechanism:** Clamped as a constant static FC2 bump for each segment.

### 4.3 Segment Duration ($T_i$) and Vehicle Speed ($V_i$)
- **Duration:** ORS segment duration $\Delta t_i$ defines the simulation budget $N_{\text{steps}} = \text{round}(\Delta t_i / dt)$.
- **Speed:** Vehicle speed is **never directly fed into the neural equations**. Speed only determines segment duration ($\Delta t_i = \Delta d_i / V_i$).
- **Distance:** Only used if distance-weighted readout ($R_D$) is requested.
- **$\text{CO}_2$ and Cost Weights:** **Zero input.** Cost metrics never enter the network, conforming to Ground Rule #3 & #4.

---

## 5. Readout Mechanisms & Decision Rules

1. **Instantaneous Steering Command:**
   $$s(t) = v_{\text{PFL3,R}}(t) - v_{\text{PFL3,L}}(t)$$
   where $s(t) > 0$ represents rightward steering intent and $s(t) < 0$ represents leftward steering intent.
2. **Cumulative Route Effort (Readout R-A):**
   $$\text{Effort}(r) = \frac{1}{\sum \Delta t_i} \sum_i \left( \frac{1}{N_i} \sum_{k=1}^{N_i} |s_i(t_k)| \right) \Delta t_i$$
3. **Route Selection:**
   $$\text{Choice} = \arg\min_{r \in \text{Routes}} \text{Effort}(r)$$
   Tie-breaking is strictly deterministic by route ID (`R1 < R2 < R3`).
