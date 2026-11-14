# Drosophila-Inspired Sustainable Route Selection

An interdisciplinary engineering design project that aims to develop a computational route-selection model inspired by the navigation mechanisms of *Drosophila melanogaster* (fruit fly).

## 1. Project Overview

Route selection is a decision-making problem that may involve several criteria. The shortest route is not always the fastest, and the fastest route may not have the lowest estimated CO₂ emissions.

This project aims to **develop a Drosophila-inspired computational model that selects one route from a predefined set of alternative road routes**. The model will be informed by scientific research on the biological mechanisms and neural circuits involved in fruit fly navigation.

The proposed system will not simulate the entire fruit fly brain or generate road routes from scratch. Instead, it will select among existing candidate routes using a simplified **Spiking Neural Network (SNN)** inspired by selected biological navigation mechanisms.

The selected route will subsequently be compared with conventional route-selection methods, particularly the shortest-route and fastest-route methods.

Route selections will be evaluated using three main criteria:

- **Distance:** The length of the route in kilometers.
- **Travel Time:** The estimated journey duration.
- **CO₂ Emissions:** The estimated carbon dioxide emissions associated with the route.

The SNN will not be forced to select a route through predefined weights favoring shorter distances, shorter travel times, or lower CO₂ emissions. Instead, the model's route-selection behavior will be examined first, and its outcomes will be evaluated afterward using these metrics.

The project does not assume that the biologically inspired model will necessarily select better or more sustainable routes. Its purpose is to investigate the model's decision-making behavior and evaluate the consequences of its selections.

## 2. Research Question

**Can a Drosophila-inspired Spiking Neural Network make route-selection decisions that differ from conventional methods, and how do these differences affect distance, estimated travel time, and estimated CO₂ emissions?**

### Supporting Questions

- Which biological mechanisms and neural circuits are involved in Drosophila navigation?
- How can selected neural circuit properties be represented computationally?
- What is the minimum neural circuit required to build an initial, functional SNN prototype?
- How can the selected neural circuit and its connections be investigated using available connectome data?
- How can the model's route selections be compared with the shortest-route and fastest-route methods?
- What trade-offs emerge among distance, travel time, and estimated CO₂ emissions?
- Under which test scenarios does the model make decisions that differ from conventional methods?

## 3. Project Objectives

The main objectives of the project are:

1. Investigate the biological mechanisms involved in Drosophila navigation.
2. Identify navigation-related neurons and neural circuits.
3. Determine a minimum neural circuit suitable for the initial SNN prototype.
4. Investigate available connectome data to examine connections among selected neurons.
5. Distinguish literature-supported biological relationships from connections verified using connectome data.
6. Translate selected biological principles into a simplified computational model.
7. Prepare a standardized dataset containing alternative road routes and their relevant attributes.
8. Develop a Drosophila-inspired route-selection SNN.
9. Implement shortest-route and fastest-route methods as comparison baselines.
10. Evaluate route selections using distance, estimated travel time, and estimated CO₂ emissions.
11. Compare the results and document the model's assumptions, limitations, and performance.

## 4. Biological Background

Fruit flies use multiple sensory and neural mechanisms during navigation.

The **Central Complex (CX)** and its associated neural circuits play important roles in processes such as representing directional information and supporting navigation-related computations.

This project will investigate relevant biological mechanisms to identify a manageable subset of neural circuits that can inform the computational model.

The following neuron types and circuit components are initial candidates for investigation:

- **E-PG neurons:** Associated with the representation of heading direction.
- **P-EN neurons:** Associated with updating directional representations during angular integration.
- **Δ7 neurons:** Investigated for their potential role in stabilizing directional representations.
- **PFNd/PFNv neurons:** Investigated for their roles in movement-related processing and transformations between coordinate frames.
- **hΔB neurons:** Investigated for their involvement in navigation-related processing.
- **PFL3 neurons:** Investigated for their role in goal-directed steering.

These roles must be supported by relevant scientific literature. The final circuit will not automatically include every candidate neuron type. The selection will depend on biological evidence, available connectome information, and the requirements of a functional computational model.

The project will distinguish between two concepts:

1. **Biological function:** What a neuron or circuit is reported to do in the fruit fly.
2. **Computational role:** How that function is simplified and represented in the proposed SNN.

For example, a biological representation of heading direction may be abstracted into a circular state representation in the computational model. Such an abstraction is an engineering modeling decision rather than a claim that the model reproduces the complete biological mechanism.

The project aims to draw inspiration from biological navigation, not to reproduce the entire biological system.

## 5. Project Scope

### Included in Scope

- Investigating Drosophila navigation and relevant neural circuits.
- Selecting a manageable subset of biological mechanisms.
- Identifying a minimum circuit for the initial SNN prototype.
- Examining open-access connectome data and neuron annotations.
- Verifying candidate neural connections where possible.
- Separating literature-based evidence from connectome-verified evidence.
- Representing selected neural circuits computationally.
- Developing a simplified Spiking Neural Network.
- Evaluating predefined alternative road routes.
- Developing a Drosophila-inspired route-selection mechanism.
- Implementing shortest-route and fastest-route baselines.
- Preparing and documenting route data.
- Evaluating distance, estimated travel time, and estimated CO₂ emissions.
- Testing the model under different route-selection scenarios.
- Comparing results and investigating trade-offs.

### Excluded from Scope

To keep the project feasible, the following are not primary objectives:

- Simulating the entire Drosophila brain or nervous system.
- Processing every neuron and connection in the complete connectome.
- Reproducing biological navigation with complete physiological accuracy.
- Claiming that fruit flies navigate human road networks.
- Reproducing proprietary route-selection algorithms used by services such as Google Maps.
- Forcing the proposed model to outperform conventional methods.
- Guaranteeing that the selected routes will have lower CO₂ emissions.
- Developing a fully functional, real-time navigation application.
- Requiring comprehensive live traffic data integration.
- Directly measuring actual vehicle emissions.

The primary objective is to develop a feasible, interpretable, and testable engineering model.

## 6. Proposed System Architecture

The system will consist of biological research, neural circuit mapping, computational modeling, route selection, and performance evaluation.

        Drosophila Navigation Research
                     |
                     v
          Candidate Neural Circuits
                     |
                     v
       Minimum Circuit Identification
                     |
                     v
         Connectome Verification
                     |
                     v
      Biological-to-Computational Mapping
                     |
                     v
       Simplified Spiking Neural Network
                     |
                     v
       Predefined Alternative Road Routes
                     |
                     v
              Route Selection
                     |
                     v
              Selected Route
                     |
                     v
          Performance Evaluation
                     |
                     v
       Distance | Travel Time | CO₂
                     |
                     v
       Comparison with Baseline Methods
                     |
                     v
             Experimental Analysis

Biological research and neural circuit mapping will inform the computational model. The route dataset will provide the alternatives evaluated by the model.
The specific method used to connect route information to the SNN will be defined after examining the biological mechanisms and available data.
The model's output must be translated into a route-selection decision through an explicit engineering mapping. This mapping will be documented separately from the biological evidence.
Distance, travel time, and estimated CO₂ emissions will be used to evaluate the selected route after the decision has been made. These metrics will not be combined into a weighted objective that forces the SNN to favor a particular outcome.

7. Proposed Workflow
Stage 1 — Biological Research
Drosophila navigation behavior, directional representation, sensory information, path integration, and relevant neural circuits will be investigated.
Expected output: A concise document describing relevant biological mechanisms, candidate neural circuits, their reported functions, and supporting scientific sources.
Stage 2 — Neural Circuit Mapping and Verification
Connections among selected neurons and circuits will be investigated using available connectome data.
Depending on data availability, neuron annotations, connection directions, and synapse counts will be examined.
The initial circuit will be selected based on:
- Relevance to the biological navigation mechanism being modeled.
- Evidence available in scientific literature.
- Connectivity information available in the connectome.
- Feasibility of implementing the circuit as a simplified SNN.
- The minimum functionality required for the prototype.
A connection that cannot be verified in the available dataset will be marked as unverified rather than automatically classified as biologically absent.
Synapse counts will not automatically be treated as direct measures of synaptic strength.
Expected outputs:
- A structured neuron and connection mapping table.
- A connectome verification table.
- A proposed minimum neural circuit.
- A minimum circuit diagram.
- A list of assumptions, uncertainties, and data limitations.
Stage 3 — Route Data Preparation
A standardized dataset containing predefined alternative road routes will be prepared.
The dataset may include:
- Origin and destination.
- Route identifier.
- Distance in kilometers.
- Estimated travel time in minutes.
- Estimated CO₂ emissions in kilograms.
- Route data source.
- Data collection date.
- CO₂ estimation method and assumptions.
All route-selection methods will use the same candidate routes to ensure a fair comparison.
The dataset may contain real, API-derived, or synthetic data, but these categories must be clearly distinguished.
Expected output: A clean, standardized, and documented route dataset.
Stage 4 — SNN Development
The selected biological principles will be translated into a simplified computational model.
Depending on the circuit selected, neurons may be represented as computational units with time-dependent membrane potentials and spike generation. A Leaky Integrate-and-Fire (LIF) model may be considered for the initial implementation.
Neurons or functional units may be represented as nodes, while their connections may be represented as directed edges.
The implementation will distinguish between:
- Connections supported by biological literature.
- Connections verified using available connectome data.
- Simplifying assumptions introduced for computational feasibility.
The SNN will receive the information required by the chosen navigation-inspired mechanism and produce a route-selection decision among the predefined alternatives.
The exact input representation, circuit dynamics, and mapping from neural activity to a selected route will be documented explicitly.
The SNN will not be assigned distance, travel-time, or CO₂ weights merely to force it toward a predetermined route-selection result.
Expected output: A working Drosophila-inspired SNN route-selection model, together with its circuit representation, parameters, and documented assumptions.
Stage 5 — Baseline Implementation
Two conventional methods will be implemented for comparison:
- Shortest Route: Selects the candidate route with the lowest distance.
- Fastest Route: Selects the candidate route with the lowest estimated travel time.
If suitable data are available, the route with the lowest estimated CO₂ emissions may also be included as an additional reference.
These methods will act as evaluation baselines. They will not determine the SNN's decision.
Expected output: Working baseline methods that use the same candidate routes as the SNN.
Stage 6 — Testing and Evaluation
The model will be tested using different route-selection scenarios.
For each scenario, the SNN-selected route will be evaluated against the shortest-route and fastest-route baselines using the predefined metrics.
The evaluation will examine:
- Whether the SNN selects the same route as either baseline.
- How its selected route differs in distance.
- How its selected route differs in estimated travel time.
- How its estimated CO₂ emissions compare with the reference routes.
- Whether the model's decisions change under different test conditions.
- Whether the results are consistent across repeated runs, where relevant.
The evaluation will not assume that a route selected by the SNN is inherently better or worse. The results will be interpreted according to the observed outcomes and documented limitations.
Expected output: Experimental results, baseline comparisons, and an analysis of the observed trade-offs.
8. Data Sources
8.1. Drosophila Connectome
Open-access connectome data will be investigated to examine connections among relevant neural circuits.
Janelia Male CNS Connectome
- Project Information
- Connectome Data Downloads
- neuPrint Interface
- 3D Connectome Explorer
The connectome will be used selectively. Rather than processing the entire dataset, the project will focus on neurons and circuits relevant to the biological research.
For each candidate connection, the team will record the available evidence, source neuron, target neuron, direction, and synapse count where accessible.
The team will distinguish between:
- Connections described in scientific literature.
- Connections observed in the selected connectome dataset.
- Connections that could not be verified.
- Assumptions introduced for the computational model.
The availability of a connection in the Male CNS dataset may depend on neuron identification, annotations, dataset coverage, and query limitations. Failure to verify a connection does not by itself prove that the connection does not exist biologically.
Synapse counts will be interpreted cautiously and will not automatically be considered direct measures of functional connection strength.
8.2. Biological Literature
Scientific publications and neuroscience resources will be used to identify navigation mechanisms and interpret neural circuit information.
Initial references include:
- Green and Maimon (2018), Current Opinion in Neurobiology. DOI: 10.1016/j.conb.2018.06.010
- Lu et al. (2022), Nature. DOI: 10.1038/s41586-021-04191-x
- Westeinde et al. (2024), Nature. https://www.nature.com/articles/s41586-024-07039-2
- Central Complex Connectome Research
Additional references will be documented in the biological research and neural circuit mapping documents.
Specific biological functions and connections will be attributed to their sources rather than assumed from neuron names alone.
8.3. Road Route Data
Alternative routes will be collected from suitable mapping or routing sources.
Potential sources include:
- OpenStreetMap
- Open-source routing tools that use OpenStreetMap data.
- Other routing services, provided their data access and usage conditions are suitable.
The data source and collection method will be documented.
Real data, API-derived data, and synthetic data will be clearly distinguished.
All compared methods will use the same candidate route set for each test case.
8.4. CO₂ Emission Estimation
CO₂ emissions will be estimated using a documented method and explicit assumptions.
Depending on data availability, the estimate may account for vehicle type, route distance, speed, fuel consumption, and emission factors.
The selected method should be applied consistently across candidate routes.
CO₂ values will be reported as estimates rather than direct measurements of actual vehicle emissions.
The limitations of the estimation method will be documented.
9. Performance Metrics
The following metrics will be used to evaluate route-selection outcomes.
Metric	Unit	Purpose
Distance	km	Measures the length of the selected route.
Estimated Travel Time	minutes	Measures the estimated journey duration.
Estimated CO₂ Emissions	kg CO₂	Estimates the environmental impact of the selected route.
Distance Difference	%	Compares the selected route with the shortest-route baseline.
Travel Time Difference	%	Compares the selected route with the fastest-route baseline.
CO₂ Difference	%	Compares estimated emissions with a specified reference route.
Agreement with Shortest Route	Yes/No	Indicates whether the SNN selects the same route as the shortest-route baseline.
Agreement with Fastest Route	Yes/No	Indicates whether the SNN selects the same route as the fastest-route baseline.
Agreement with Lowest-CO₂ Route	Yes/No	Indicates whether the SNN selects the candidate with the lowest estimated emissions.


Percentage Difference Formulas
Distance Difference
((Selected Route Distance - Shortest Route Distance)
 / Shortest Route Distance) × 100

Travel Time Difference
((Selected Route Travel Time - Fastest Route Travel Time)
 / Fastest Route Travel Time) × 100

CO₂ Difference
((Selected Route CO₂ - Reference Route CO₂)
 / Reference Route CO₂) × 100

The reference route used for the CO₂ comparison must be clearly identified.
A positive percentage difference means the selected route has a higher value than the reference for that metric. A negative percentage difference means it has a lower value.
If a reference value is zero or unavailable, the percentage difference must not be calculated using the formula above. The limitation should instead be documented, and an appropriate alternative comparison may be reported.
These metrics are used for evaluation after route selection. They are not combined into a weighted score that determines the SNN's choice.
10. Test Scenarios
The model will be evaluated under different scenarios to investigate its route-selection behavior.
Example scenarios include:
1. Different Shortest and Fastest Routes: The route with the lowest distance differs from the route with the lowest estimated travel time.
2. Longer Route with Lower Estimated CO₂: A longer candidate route has lower estimated emissions than a shorter alternative.
3. Different Best Routes Across Metrics: The shortest, fastest, and lowest-CO₂ routes are all different.
4. Changes in Directional Information: Heading- or direction-related inputs are varied if supported by the model.
5. Increasing Number of Candidate Routes: The number of alternative routes available to the model is increased.
6. Repeated Runs: The same scenario is run multiple times to examine the consistency of the SNN's decisions, where applicable.
7. Tied Route Attributes: Two or more candidate routes have equal or very similar values for one or more metrics.
The final test dataset and evaluation method will be documented separately.
These scenarios are designed to investigate the model's behavior, not to guarantee a particular result.
11. Interdisciplinary Team Responsibilities
Molecular Biology and Genetics
- Investigate Drosophila navigation behavior.
- Identify relevant biological mechanisms and neural circuits.
- Explain the reported biological functions of selected neurons and circuits.
- Prepare a concise biological research document supported by scientific sources.
- Review whether the computational abstractions are consistent with the cited biological evidence.
Biomedical Engineering
- Investigate connections among selected neurons and circuits.
- Examine available connectome data.
- Prepare the neuron and connection mapping table.
- Record source neurons, target neurons, connection directions, and synapse counts where available.
- Help identify a feasible minimum circuit for the initial SNN prototype.
- Distinguish verified data from assumptions and unverified connections.
- Document data limitations and modeling assumptions.
- Prepare the minimum circuit diagram.
Software Development
- Define the development environment and dependencies.
- Prepare route data structures and processing infrastructure.
- Develop data validation and preprocessing procedures.
- Implement the shortest-route and fastest-route baselines.
- Develop the Drosophila-inspired SNN model.
- Implement the mapping from model output to a selected candidate route.
- Integrate the model with the route dataset.
- Produce reproducible evaluation outputs.
- Maintain the GitHub repository and technical documentation.
Industrial Engineering
- Define performance metrics and comparison methods.
- Design route-selection test scenarios.
- Prepare and document route test data.
- Define the CO₂ estimation method and assumptions.
- Compare the SNN's selections with the baseline routes.
- Analyze differences in distance, travel time, and estimated CO₂ emissions.
- Investigate trade-offs without assuming that one metric must dominate the others.
- Summarize experimental findings.
12. Expected Deliverables
The expected project deliverables are:
1. Biological Navigation Research Document.
2. Neural Circuit Mapping Table.
3. Connectome Verification Table.
4. Minimum SNN Circuit Diagram.
5. Documented Modeling Assumptions and Limitations.
6. Standardized Route Dataset.
7. Drosophila-Inspired SNN Route-Selection Model.
8. Shortest-Route and Fastest-Route Baselines.
9. Route-Selection Evaluation Framework.
10. Experimental Results and Baseline Comparisons.
11. Analysis of Distance, Travel Time, and Estimated CO₂ Trade-offs.
12. Final Technical Report.
Together, these deliverables will document the engineering design, implementation, and evaluation of the proposed system.
13. Assumptions and Limitations
Important project limitations include:
- The computational model will simplify biological navigation mechanisms.
- The selected neural circuits may not represent every mechanism involved in Drosophila navigation.
- Connectome connections alone do not fully explain neural dynamics or biological function.
- The available connectome may not verify every connection reported in the literature.
- Biological circuit properties must be mapped to computational functions through explicit modeling assumptions.
- The mapping from neural activity to a human road-route choice is an engineering abstraction.
- Drosophila does not biologically navigate human road networks; the project applies selected navigation principles to a different problem domain.
- The SNN's output may depend on its architecture, parameters, input representation, and route-choice mapping.
- Available route and travel-time data may not represent all real traffic conditions.
- CO₂ estimates depend on the chosen estimation method and its assumptions.
- Results may depend on the number and characteristics of candidate routes.
- A decision that differs from a conventional method does not automatically indicate better performance.
- Lower estimated CO₂ emissions do not imply that a route is better under every metric.
- The shortest or fastest baseline is a comparison reference, not a required target for the SNN.
These limitations will be considered when interpreting the experimental results.
14. Reproducibility and Project Management
To support reproducible experiments:
- Source code and data preparation scripts will be maintained under version control.
- Data sources and access dates will be documented.
- Consistent units will be used for route attributes.
- Real, API-derived, and synthetic data will be distinguished.
- Missing values and preprocessing decisions will be documented.
- CO₂ estimation assumptions will be recorded.
- All compared methods will use the same candidate routes.
- Model configurations and parameters will be recorded.
- Neural circuit sources and verification status will be documented.
- Experimental results will be stored in a structured format.
- API keys, credentials, and other confidential information will not be committed to the repository.
Large datasets may be stored outside GitHub due to repository size or licensing restrictions. If so, the method for accessing the required data will be documented.
15. Future Work
The following extensions may be considered if time and resources permit:
- Incorporating additional neural circuits after their relevance and connectivity have been verified.
- Testing alternative computational representations of neural connections.
- Investigating more detailed neural dynamics.
- Exploring different mappings between neural activity and candidate route selection.
- Evaluating additional route characteristics.
- Testing the model in different geographic areas.
- Investigating more detailed traffic and vehicle-emission models.
- Developing a user interface to visualize route-selection decisions.
These extensions are optional. The priority is to complete and evaluate the core model.
16. Expected Project Contribution
This project aims to develop a small, testable engineering system that combines biological navigation research, computational decision-making, and sustainability evaluation.
By translating selected principles of Drosophila navigation into a simplified Spiking Neural Network, the project will investigate how biologically inspired route-selection decisions compare with conventional methods.
The main contribution is the experimental investigation of the following questions:
- Which route does the proposed SNN select?
- How do its decisions differ from conventional route-selection methods?
- How do its decisions affect distance, estimated travel time, and estimated CO₂ emissions?
- What trade-offs emerge across different test scenarios?
- Which aspects of the model's behavior can be explained by the selected neural circuit and the engineering assumptions?
The project prioritizes a feasible and interpretable engineering design rather than a complete simulation of the biological brain.

## 17. Implemented Architecture, Parameter Registry, and Audited Benchmark Results (T0–T11)

### 17.1. Model Architecture and Grounding
- **Primary Model ($M_1$):** Central Complex (CX) steering circuit (E-PG heading bump + FC2 allocentric goal -> PFL3 L/R steering cells) implemented both as continuous rate and full Leaky Integrate-and-Fire (LIF) SNN (`Source/Model/m1_cx_spiking.py`).
- **Baseline Models ($B_1$–$B_8$):** $B_1$ (Shortest), $B_2$ (Fastest), $B_3$ (Min-CO₂), $B_4$ (Random seed), $B_5$ (Geometric angular heading error $\sum |\Delta\theta_i|\Delta t_i$), $B_6$ (Min absolute turning $\sum |\Delta\theta_i|$), $B_7$ (Min turn density deg/km), $B_8$ (Fixed-goal angular error).
- **Connectome Constraints:** Derived from Janelia `male-cns:v1.0` (queried 2026-11-04) with target-normalized synaptic weights and degree-preserving shuffled controls (`Source/Model/m1_cx_connectome.py`).
- **Parameter Registry:** All parameters frozen in `Source/Model/config/m1_parameters.json` with strict provenance tags (`literature`, `connectome`, or `assumption`).

### 17.2. Open Items & Explicit Disclosures
1. **$M_1$ is an Engineering Abstraction:** $M_1$ is inspired by and constrained by fruit fly navigation mechanisms; it does not simulate fly cognition or assert that flies select human highways.
2. **Open Item 1 (E8 Functional Role):** Anatomical synapses between hΔB and PFL3 (32 synapses across 10 cell pairs) are verified in `male-cns:v1.0` and Hulse et al. (2021), but their functional role in steering dynamics remains uncharacterized in literature and is marked as an open item.
3. **Open Item 2 (CO₂ Emission Curve):** Speed-dependent emission factors are currently placeholder assumptions until official industrial engineering tables (IE1 / COPERT) are incorporated.
4. **Open Item 3 (PFL3 Phase Offset):** Anatomical shift of $\pm 45^\circ$ ($\pm \pi/4$) follows Westeinde et al. (2024); final confirmation by the biology team is pending.
5. **Scenario Hygiene & Distance Range:** Initial 38 candidate scenarios were filtered down to 32 verified scenarios ($d_{\text{straight}} \ge 2.0\text{ km}$, range $3.45\text{ km} - 46.58\text{ km}$) to remove geocoding artifacts (e.g., former S04 at $0.354\text{ km}$). The previously reported "451 km" was a prose typo for 45.1/46.58 km.
6. **Materiality Threshold:** The $\ge 1.0\%$ threshold used in divergence analyses is a temporary project placeholder pending formal operational thresholds from Industrial Engineering.

### 17.3. Benchmark Results Across 32 Verified Scenarios

#### Cohort Agreement Summary
| Cohort | Count | $C_1 \text{ vs } B_5$ (Geom) | $C_1 \text{ vs } B_1$ (Shortest) | $C_1 \text{ vs } B_2$ (Fastest) | $B_1 \text{ vs } B_5$ | $C_3 \text{ vs } B_8$ (Fixed) | $C_1 \text{ eq Lowest Detour}$ | Time vs Dist Effort |
|---|---|---|---|---|---|---|---|---|
| **All Scenarios** | 32 | **29/32 (90.6%)** | 27/32 (84.4%) | 21/32 (65.6%) | 27/32 (84.4%) | 27/32 (84.4%) | 27/32 (84.4%) | 30/32 (93.8%) |
| **Trade-off ($B_1 \neq B_2$)** | 11 | **10/11 (90.9%)** | 8/11 (72.7%) | 2/11 (18.2%) | 7/11 (63.6%) | 9/11 (81.8%) | 8/11 (72.7%) | 10/11 (90.9%) |
| **No-Trade-off ($B_1 = B_2$)** | 21 | **19/21 (90.5%)** | 19/21 (90.5%) | 19/21 (90.5%) | 20/21 (95.2%) | 18/21 (85.7%) | 19/21 (90.5%) | 20/21 (95.2%) |

#### Baseline Comparison of Key Variants ($N = 32$)
| Model | $B_5$ (Static Geom) | $B_{5\text{-int}}$ (Integrated $\sigma=0$) | $B_6$ (Min Turning) | $B_7$ (Turn Density) | $B_8$ (Fixed Goal) |
|---|---|---|---|---|---|
| **$C_2$ (Dynamic Attractor, $\sigma=0$)** | 29/32 (90.6%) | 29/32 (90.6%) | 17/32 (53.1%) | 12/32 (37.5%) | 25/32 (78.1%) |
| **$C_4$ (Anatomical Connectome)** | 12/32 (37.5%) | 12/32 (37.5%) | 16/32 (50.0%) | 16/32 (50.0%) | 10/32 (31.2%) |
| **$C_7$ (Congruence Readout)** | 14/32 (43.8%) | 14/32 (43.8%) | 18/32 (56.2%) | **21/32 (65.6%)** | 16/32 (50.0%) |

#### Spiking LIF vs. Rate Model Verification
All 32 scenarios were executed with `SpikingPFLModel` (LIF: $v_{\text{rest}}=-70\text{ mV}$, $v_{\text{thresh}}=-45\text{ mV}$, $v_{\text{reset}}=-65\text{ mV}$, $\tau_m=20\text{ ms}$, refractory=$2\text{ ms}$; all tagged `assumption`), achieving **31/32 (96.9%) route choice agreement** with the continuous rate model.

### 17.4. Scientific Conclusion & Rigorous Peer-Audit Across All Critiques

#### 1. Frozen PB Glomerulus Mapping and Independent Neurophysiological Selection
- **Evaluated PB Mapping Configurations:**
  1. *Config 1 (Linear 16-Glomerulus Gradient):* $0^\circ \to 360^\circ$ linear sequence from L8 to R8. Rejected due to failure in P1/P2 (loss of bilateral symmetry and contralateral motor inversion).
  2. *Config 2 (Semicircle Half-Bridge - Previous Buggy Implementation):* $180^\circ$ per hemisphere with $22.5^\circ$ spacing. Rejected in P6 test ($\text{std} = 0.1367$, severe compass-dependent steering ripple and false nullings).
  3. *Config 3 (Bilateral Full-Circle Double-Bump - Selected & Frozen):* Each hemisphere of the Protocerebral Bridge (R1..R8 and L1..L8) independently represents a complete $360^\circ$ circle with $45^\circ$ spacing ($R_k = 180^\circ - (k-1)\times 45^\circ$, $L_k = 180^\circ + (k-1)\times 45^\circ$).
- **Selection Criterion & $B_5$ Blindness:** Config 3 was selected **blindly before running any route simulations**, purely because it was the only configuration satisfying the four foundational neurophysiological sanity tests (P1, P2, P3, P6). $B_5$ route agreement was never an optimization loss.
- **Freeze Status:** The PB glomerulus mapping is declared **FROZEN (DONDURULDU)**; no further adjustment of angles or weights will be performed.

#### 2. P6 Threshold Justification, Residual Azimuthal Ripple, and Bilateral Symmetrization
- **P6 Invariance Justification & Residual Ripple (`c4_p6_rotational_invariance_audit.csv`):**
  - While continuous mathematical models ($C_1$) have $\text{std} = 0.0$, biological connectomes tile space with 8 discrete columns, creating an inevitable 8-fold spatial Nyquist ripple.
  - $C_4$'s peak steering amplitude is **$0.2229$**. At $+30^\circ$ heading error, mean steering is $-0.1031$ and standard deviation across 8 global compass headings is **$\text{std} = 0.0285$** (residual ripple ratio: **$12.78\%$** of peak amplitude).
  - The threshold $\text{std} < 0.05$ ensures that ripple remains $< 22\%$ of peak amplitude, preserving invariant steering sign (always negative, $-0.1364$ to $-0.0545$, with zero sign flips).
- **Left-Right Symmetrization Experiment (`c4_symmetrized_comparison_32.csv`):**
  - When bilateral reflection symmetry is enforced on $C_4$ ($s_{\text{sym}}(\theta, g) = \frac{1}{2}[s(\theta, g) - s(-\theta, -g)]$), standard deviation drops to $0.0270$ and agreement with $B_5$ increases from **24 / 32 (75.0%)** to **26 / 32 (81.2%)**.
  - Symmetrization corrects 4 scenarios (S04, S06, S07, S25) toward $B_5/C_1$, while altering 2 scenarios (S21, S30).
  - **Conclusion:** At least half of the 8 residual discrepancies between $C_4$ and $C_1$ stem from individual specimen asymmetry in `male-cns:v1.0` (e.g. 379 vs 357 DNa02 synapses), while the rest arise from 8-column azimuthal discretization.

#### 3. Degree-Preserving Shuffled Wiring Control on Calibrated $C_4$ (250 Seeds)
- Shuffled network control benchmarked across 250 seeds (`c4_calibrated_shuffled_control_250_seeds.csv`):
  - **Shuffled Agreement Mean:** **16.13 / 32 (50.4%)** (consistent with chance level $\approx 50\%$).
  - **Standard Deviation:** 3.25 (10.2%); Min: 6, Max: 25.
  - **95th Percentile:** 21.0; 99th Percentile: 22.0.
  - **Intact Calibrated $C_4$ Agreement:** **24 / 32 (75.0%)**.
  - **Empirical Permutation $p$-value:** **$p = 0.0040$** (only 1 of 250 shuffled seeds achieved $\ge 24$ matches).
- Connectome synaptic wiring provides statistically significant route selection performance over shuffled topologies.

#### 4. Model-Specific 2% Indifference Threshold (Tie) Breakdown (`tie_breakdown_per_model_32.csv`)
Evaluating a 2% score margin ($\Delta \le 2.0\%$) between top candidate routes separately for each model:
- **Ties Identified per Model:**
  - $B_5$: 1 scenario (S04, margin 1.21%).
  - $C_1$: 1 scenario (S04, margin 0.70%).
  - $C_6$ ($\alpha=1.0$): 2 scenarios (S04 margin 0.73%; S06 margin 1.83%).
  - $C_4$: 3 scenarios (S04 margin 0.12%; S07 margin 0.04%; S32 margin 1.49%).
- **Disaggregated Agreement Table ($N=32$):**

| Model | Strict Match | Operational Tie Match | Disagreement | Total Compatibility |
|---|---|---|---|---|
| **$C_1$ (Ideal PFL3)** | **29 / 32 (90.6%)** | **1 / 32 (3.1%)** (S04) | 2 / 32 (6.2%) (S11, S17) | **30 / 32 (93.8%)** |
| **$C_6$ (PFL3+PFL2, $\alpha=1.0$)** | **30 / 32 (93.8%)** | **1 / 32 (3.1%)** (S04) | 1 / 32 (3.1%) (S06)* | **31 / 32 (96.9%)** |
| **$C_4$ (Calibrated Connectome)** | **24 / 32 (75.0%)** | **2 / 32 (6.2%)** (S07, S32) | 6 / 32 (18.8%) | **26 / 32 (81.2%)** |

*\*Note: In S06, $C_6$ exhibits an operational tie between R2 and R3 (margin 1.83%), but neither matches $B_5$'s choice of R1 (margin 8.65%); thus S06 remains an incompatible choice.*

#### 5. Status of $C_6$ Formulation & $\alpha$-Dependent Agreement
- **Model Status:** The $C_6$ readout equation ($\text{Cost} = |\Delta\text{PFL3}| + \alpha \cdot \text{PFL2}$) is an **empirical behavioral integration hypothesis designed by this project team**, not an equation published in literature. In anatomy, PFL2 and PFL3 project to distinct premotor channels.
- **Default Gain:** Nominal $\alpha = 1.0$ balances backward anti-goal penalty against lateral steering.
- **$\alpha$-Dependent Convergence (`c6_pfl2_alpha_sensitivity.csv`):**
  - $\alpha \in [0.00, 0.20] \implies \mathbf{29 / 32}$ (90.6%) (pure PFL3 behavior)
  - $\alpha \in [0.30, 0.50] \implies \mathbf{30 / 32}$ (93.8%)
  - $\alpha \in [0.75, 1.50] \implies \mathbf{31 / 32}$ (96.9%) (supplementary metric: one-sided binomial $p = 1.37 \times 10^{-10}$)
  - $\alpha \in [2.00, 5.00] \implies \mathbf{32 / 32}$ (100.0%)
  - $\alpha \ge 10.00 \implies \mathbf{31 / 32}$ (96.9%) (over-penalization of minor re-orientations)

#### 6. Verified Literature Sources & Precise Citations
- **Hulse et al. 2021 eLife (DOI: 10.7554/eLife.66039):**
  - $\Delta7$ Neurotransmitter (p. 47): Verified as glutamatergic (inhibitory via GluCl channels).
  - PFL Phase Shifts (pp. 77, 79, 139, 140): Verified as PFL1 1-column (~45°), PFL2 4-column (~180°), and PFL3 2-column (~90°).
- **Phase Shift Provenance:** 90° originates from Hulse et al. 2-column anatomy; $\pm 73^\circ$ originates computationally from Janelia connectome synapse matrix center-of-mass. (Unverified claim attributing $\pm 65-75^\circ$ to Westeinde et al. has been removed).
- **Wiener Drift Formula:** $\sigma \sqrt{T}$ is the standard deviation; mean absolute error is $\mathbb{E}[|\Delta\theta|] = \sigma \sqrt{T}\sqrt{2/\pi} \approx 0.7979 \cdot \sigma \sqrt{T}$.
- **Attractor Stability:** Dynamic neural ring attractor $C_2$ exhibits slightly lower consistency $K$ than neuron-free integrator $B_{5\text{-int}}$ across all noise scales (%94.4 vs %97.8 at $\sigma=0.001$), confirming open-loop integration susceptibility.

#### 7. Exploratory Assessment of $C_7$ Congruence Readout
- Designated as **`Exploratory`**. $C_7$ highway distance share (35.82%) is nearly identical to $B_5$ (35.83%), reflecting turn-count reduction rather than dedicated highway optimization.
