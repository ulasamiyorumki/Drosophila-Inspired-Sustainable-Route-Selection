# Drosophila-Inspired Sustainable Route Selection

An interdisciplinary design project exploring how biological navigation mechanisms in *Drosophila melanogaster* (the fruit fly) can inspire computational route-selection models.

## 1. Project Overview

Route selection is a multi-criteria decision problem. The shortest route is not necessarily the fastest, and the fastest route does not necessarily have the lowest estimated CO₂ emissions.

This project aims to develop a **Drosophila-inspired computational model** that selects among predefined alternative road routes. The model will be informed by research on fruit fly navigation and selected neural circuits involved in navigation-related processes.

Rather than simulating the entire fly brain or generating road routes from scratch, the proposed system will evaluate existing route alternatives and select one using a simplified computational model inspired by biological navigation mechanisms.

The selected route will be compared with conventional routing baselines, particularly the shortest-path and fastest-path methods.

The project will evaluate route selections using three primary criteria:

- **Distance:** Route length in kilometres.
- **Travel Time:** Estimated journey duration in minutes.
- **CO₂ Emissions:** Estimated carbon dioxide emissions in kilograms.

The project does not assume that the biologically inspired model will necessarily produce better or more sustainable routes. Instead, it investigates the model's decision-making behaviour and evaluates the consequences of its decisions.

## 2. Research Question

**Can a Drosophila-inspired computational model produce route selections that differ from conventional routing methods, and how do these differences affect distance, travel time, and estimated CO₂ emissions?**

### Supporting Questions

- Which biological mechanisms and neural circuits in Drosophila are relevant to navigation?
- How can selected neural circuit properties be represented computationally?
- How can the proposed model be compared with shortest-path and fastest-path methods?
- What trade-offs arise between distance, travel time, and estimated CO₂ emissions?
- Under which test scenarios does the model make decisions that differ from conventional methods?

## 3. Project Objectives

The main objectives are to:

1. Research the biological mechanisms involved in Drosophila navigation.
2. Identify a relevant subset of navigation-related neurons and neural circuits.
3. Investigate publicly available connectome data to understand the connections between selected neurons.
4. Translate selected biological principles into a simplified computational representation.
5. Prepare a standardized dataset containing alternative road routes and their attributes.
6. Develop a Drosophila-inspired route-selection model.
7. Implement shortest-path and fastest-path baseline methods.
8. Evaluate the selected routes using distance, travel time, and estimated CO₂ emissions.
9. Compare the results and document the model's assumptions, limitations, and performance.

## 4. Biological Background

Fruit flies use multiple sensory and neural mechanisms during navigation.

The **Central Complex (CX)** and associated neural circuits play important roles in navigation-related computations, including heading representation and the integration of information relevant to movement and orientation.

This project will investigate relevant biological mechanisms and identify a suitable subset of neural circuits that can inform the computational model.

The biological research will guide the modelling process. The exact neural circuits, computational representation, and decision mechanism will be determined based on scientific evidence and data availability.

The project will use biological inspiration rather than attempt to reproduce the complete biological navigation system.

## 5. Project Scope

### In Scope

- Researching Drosophila navigation and relevant neural circuits.
- Identifying a manageable subset of biological mechanisms.
- Investigating publicly available connectome and neuron-annotation data.
- Representing selected neural circuit information computationally.
- Evaluating predefined alternative road routes.
- Developing a simplified Drosophila-inspired selection mechanism.
- Implementing shortest-path and fastest-path baselines.
- Preparing route data and documenting data sources.
- Evaluating distance, travel time, and estimated CO₂ emissions.
- Testing the model under different route-selection scenarios.
- Comparing results and discussing observed trade-offs.

### Out of Scope

To maintain feasibility, the project does not aim to:

- Simulate the entire Drosophila brain or nervous system.
- Process every neuron and connection in the complete connectome.
- Reproduce biological navigation with complete physiological accuracy.
- Claim that fruit flies navigate human road networks.
- Reproduce proprietary routing algorithms such as Google Maps.
- Guarantee that the proposed model will outperform conventional methods.
- Guarantee that selected routes will have lower CO₂ emissions.
- Build a fully operational real-time navigation application.
- Require comprehensive live traffic integration.
- Directly measure actual vehicle emissions.

The primary objective is to develop a feasible, interpretable, and testable engineering model.

## 6. Proposed System Architecture

The proposed system consists of interconnected biological research, computational modelling, route evaluation, and comparison stages.

```text
       Biological Navigation Research
                     |
                     v
        Relevant Neural Circuits
                     |
                     v
          Neural Circuit Mapping
                     |
                     v
       Simplified Computational Model
                     |
                     |
                     v
       Predefined Alternative Routes
                     |
                     v
              Route Features
                     |
                     v
       Drosophila-Inspired Selection
                     |
                     v
              Selected Route
                     |
                     v
            Performance Evaluation
                     |
                     v
       Distance | Time | Estimated CO₂
                     |
                     v
          Comparison with Baselines
```

The biological research and neural circuit mapping will inform the computational model, while the route dataset will provide the alternatives evaluated by the system.

The exact integration of neural circuit information and route features will be finalized after the relevant biological mechanisms and available data have been investigated.

## 7. Proposed Workflow

### Stage 1 — Biological Research

Investigate Drosophila navigation behaviour, heading representation, sensory information, path integration, and relevant neural circuits.

**Expected output:** A concise biological specification identifying relevant mechanisms, neural circuits, and their proposed navigation roles.

### Stage 2 — Neural Circuit Mapping

Investigate connections between the selected neurons and circuits using available connectome data.

Where available, examine neuron annotations, connection direction, and synapse counts or other connection measures.

**Expected output:** A structured neuron-connection mapping and a proposed computational representation.

### Stage 3 — Route Data Preparation

Prepare a standardized dataset containing predefined alternative routes.

Potential attributes include:

- Starting point and destination.
- Route identifier.
- Distance in kilometres.
- Estimated travel time in minutes.
- Estimated CO₂ emissions in kilograms.
- Route source and data provenance.
- CO₂ estimation method and assumptions.

All routing methods will use the same candidate alternatives to support a fair comparison.

**Expected output:** A clean, documented route dataset.

### Stage 4 — Computational Model Development

Translate selected biological principles into a simplified computational model.

Depending on the research findings, selected neurons or functional units may be represented as nodes, with their relationships represented as directed edges.

The model will evaluate predefined route alternatives and produce a route-selection decision.

**Expected output:** A working Drosophila-inspired route-selection model.

### Stage 5 — Baseline Implementation

Implement conventional methods for comparison:

- **Shortest Path:** Selects the candidate route with the minimum distance.
- **Fastest Path:** Selects the candidate route with the minimum estimated travel time.

The minimum-CO₂ route may also be used as a reference when the available data support a meaningful comparison.

### Stage 6 — Testing and Evaluation

Test the proposed model under different route-selection scenarios.

Compare the selected routes and evaluate their performance using the defined metrics.

**Expected output:** Experimental results, baseline comparisons, and an analysis of observed trade-offs.

## 8. Data Sources

### 8.1. Drosophila Connectome

The project may use publicly available connectome data to investigate the connectivity of relevant neural circuits.

**Janelia Male CNS Connectome**

- [Project Overview](https://www.janelia.org/project-team/flyem/male-cns-connectome)
- [Data Downloads](https://janelia-flyem.github.io/male-cns/download/)
- [NeuPrint Interface](https://neuprint.janelia.org/?dataset=male-cns%3Av1.0&qt=findneurons)
- [3D Connectome Explorer](https://male-cns.janelia.org/explore/)

The connectome will be used selectively. The project will focus on neurons and circuits relevant to navigation rather than attempting to process the entire dataset.

Connection measures, including synapse counts, will be interpreted carefully. They will not automatically be treated as exact biological connection strengths.

### 8.2. Biological Literature

Scientific publications and neuroscience resources will be used to identify relevant navigation mechanisms and interpret neural circuit information.

A relevant starting point is:

- [Central Complex Connectome Research](https://pmc.ncbi.nlm.nih.gov/articles/PMC9477501/)

Additional scientific sources will be documented in the biological research and neural mapping deliverables.

### 8.3. Road Route Data

Alternative road routes will be collected from an appropriate map or routing data source.

Potential sources include:

- [OpenStreetMap](https://www.openstreetmap.org/)
- Open-source routing tools that use OpenStreetMap data.
- Other routing services, subject to data availability and usage conditions.

The final source and collection method will be documented.

Real, API-derived, and synthetic data will be clearly distinguished.

### 8.4. CO₂ Estimation

CO₂ emissions will be estimated using a documented method and explicit assumptions.

Depending on data availability, the calculation may consider vehicle type, distance, speed, fuel consumption, and emission factors.

Estimated emissions will be reported as estimates rather than direct measurements.

## 9. Evaluation Metrics

The primary evaluation metrics are:

| Metric | Unit | Purpose |
|---|---|---|
| Distance | km | Measures the selected route's length. |
| Estimated Travel Time | minutes | Measures the expected journey duration. |
| Estimated CO₂ Emissions | kg CO₂ | Estimates the environmental impact of the route. |
| Distance Difference | % | Compares the selected route with the shortest-path reference. |
| Travel-Time Difference | % | Compares the selected route with the fastest-path reference. |
| CO₂ Difference | % | Compares estimated emissions with a defined reference route. |
| Agreement with Shortest Path | Yes/No | Indicates whether the selected route matches the shortest-path choice. |
| Agreement with Fastest Path | Yes/No | Indicates whether the selected route matches the fastest-path choice. |
| Agreement with Minimum-CO₂ Route | Yes/No | Indicates whether the selected route matches the lowest-emission candidate. |

### Percentage Difference Formulas

**Distance Difference**

```text
((Selected Distance - Shortest Distance) / Shortest Distance) × 100
```

**Travel-Time Difference**

```text
((Selected Travel Time - Fastest Travel Time) / Fastest Travel Time) × 100
```

**CO₂ Difference**

```text
((Selected CO₂ - Reference CO₂) / Reference CO₂) × 100
```

The reference used for the CO₂ comparison must be explicitly specified.

A positive percentage indicates a higher value than the reference, while a negative percentage indicates a lower value.

## 10. Test Scenarios

The model will be evaluated using scenarios designed to reveal differences between routing methods.

Potential scenarios include:

1. **Different Shortest and Fastest Routes:** The minimum-distance route differs from the minimum-time route.
2. **Longer Route with Lower CO₂:** A longer candidate route has lower estimated emissions.
3. **Different Optimal Candidates:** The shortest, fastest, and lowest-CO₂ routes are different.
4. **Changing Directional Inputs:** Heading-related inputs vary, if supported by the implemented model.
5. **Increasing Route Alternatives:** The number of candidate routes increases.

The final test dataset and evaluation procedure will be documented.

The scenarios are intended to investigate the model's behaviour, not to guarantee a particular result.

## 11. Interdisciplinary Team Responsibilities

### Molecular Biology and Genetics

- Research Drosophila navigation behaviour.
- Identify relevant biological mechanisms and neural circuits.
- Explain the biological functions of selected circuits.
- Provide a concise biological specification supported by scientific sources.

### Biomedical Engineering

- Investigate connections between selected neurons and circuits.
- Examine available connectome data.
- Prepare a neuron-to-neuron mapping.
- Propose computational representations of the selected circuits.
- Document data limitations and modelling assumptions.

### Software Development

- Establish the development environment and dependencies.
- Prepare the route data pipeline and data structures.
- Implement data validation and preprocessing.
- Develop shortest-path and fastest-path baselines.
- Implement the Drosophila-inspired computational model.
- Integrate the model with the route dataset.
- Produce reproducible evaluation outputs.
- Maintain the GitHub repository and technical documentation.

### Industrial Engineering

- Define performance metrics and comparison methods.
- Design route-selection test scenarios.
- Prepare and document route test data.
- Specify the CO₂ estimation method and assumptions.
- Analyse performance differences and trade-offs.
- Summarize experimental findings.

## 12. Expected Deliverables

The project is expected to produce:

1. Biological Navigation Specification.
2. Neural Circuit Mapping.
3. Standardized Route Dataset.
4. Computational Route-Selection Model.
5. Shortest-Path and Fastest-Path Baselines.
6. Evaluation Framework.
7. Experimental Results and Comparisons.
8. Final Technical Report.

These deliverables will collectively form the proposed engineering design and its evaluation.

## 13. Assumptions and Limitations

The project has several important limitations:

- The computational model will simplify biological navigation mechanisms.
- Selected neural circuits may not represent every mechanism involved in Drosophila navigation.
- Connectome connectivity alone does not fully explain neural dynamics or function.
- Mapping biological circuit properties to route-selection features requires explicit modelling assumptions.
- Route and travel-time data may not represent all real-world traffic conditions.
- CO₂ estimates depend on the chosen estimation method and assumptions.
- Results may depend on the number and characteristics of candidate routes.
- A different decision from conventional routing methods does not automatically imply better performance.
- Lower estimated CO₂ emissions do not necessarily mean that a route is better according to every evaluation criterion.

These limitations will be considered when interpreting the experimental results.

## 14. Reproducibility and Project Management

To support reproducible experiments:

- Keep source code and data-preparation scripts under version control.
- Document dataset sources and retrieval dates.
- Use consistent units for route attributes.
- Distinguish real, API-derived, and synthetic data.
- Document missing values and preprocessing decisions.
- Record CO₂ estimation assumptions.
- Use the same candidate routes for all compared selection methods.
- Record model configurations and parameters.
- Save evaluation results in a structured format.
- Do not commit API keys, credentials, or other secrets to the repository.

Large datasets may be stored separately when repository size or licensing makes version control impractical. Instructions for obtaining the required data should then be documented.

## 15. Future Work

Potential extensions include:

- Incorporating additional verified navigation-related neural circuits.
- Testing alternative computational representations of neural connectivity.
- Exploring more detailed neural dynamics if time and results justify the additional complexity.
- Evaluating additional route-selection criteria.
- Testing routes from additional geographical regions.
- Investigating more detailed traffic and vehicle-emission models.
- Developing a user interface for visualizing route-selection decisions.

These extensions are optional and will be considered after the core model and evaluation framework are established.

## 16. Expected Contribution

This project aims to connect biological navigation research with computational decision-making and sustainability evaluation through a small, testable engineering system.

By translating selected principles from Drosophila navigation into a simplified computational model, the project will investigate how biologically inspired decision-making compares with conventional route-selection methods.

The main contribution will be an experimental evaluation of:

- What the proposed model selects.
- How its decisions differ from conventional baselines.
- How those decisions affect distance, travel time, and estimated CO₂ emissions.
- Which trade-offs emerge under different test scenarios.

The project prioritizes a feasible and interpretable engineering design rather than a complete biological brain simulation.

---

**Project:** Drosophila-Inspired Sustainable Route Selection  
**Approach:** Biologically inspired computational route selection  
**Primary evaluation criteria:** Distance, estimated travel time, and estimated CO₂ emissions  
**Project type:** Interdisciplinary Design Project