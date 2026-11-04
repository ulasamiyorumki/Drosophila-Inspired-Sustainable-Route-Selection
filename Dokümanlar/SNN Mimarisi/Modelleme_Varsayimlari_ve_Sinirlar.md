# Modeling assumptions and limitations

## First prototype question

The first working model asks: **Given a fixed set of route options and a fixed evaluation rule, does the model choose a route consistently?** This is a software/model-behavior test, not a claim that a fly neuron chooses road routes.

## Stage 0 assumptions

- Use one saved route-data snapshot for every candidate in a comparison. Record source and retrieval time.
- Inputs may include route identity, distance, estimated duration and CO₂ only when available and defined. If CO₂ is estimated, record vehicle class, emission factor and calculation method.
- Normalize unlike units before combining them. The team selects and records feature weights; connectome data do not supply these preferences.
- Represent each candidate with an artificial SNN unit or group. LIF dynamics, competition and winner-take-all/argmax are modeling choices, not identified Drosophila cell types.
- Define tie-breaking, missing-value handling and determinism. Repeat identical inputs and parameters. If stochastic, fix and report the random seed.
- Compare with a transparent reference such as the lowest normalized weighted cost. Report agreement and repeatability separately.

## Biological additions are staged

1. **Heading state and update:** E-PG neurons are associated with heading representation; P-EN1/P-EN2 and Δ7 participate in heading-circuit dynamics. These roles do not show road-route cost selection. [Green et al. 2021](https://pmc.ncbi.nlm.nih.gov/articles/PMC8356802/); [Franconville et al. 2018](https://elifesciences.org/articles/37017).
2. **Movement-coordinate transformation:** PFN neurons and hΔ interneurons contribute to transforming body-centric movement information into world-centric coordinates. [Lu et al. 2022](https://www.nature.com/articles/s41586-021-04191-x).
3. **Goal and steering:** FC2 and PFL3 participate in goal-direction and steering-related circuits; this is not evidence of global road-map planning. [Hulse et al. 2024](https://www.nature.com/articles/s41586-023-07006-3); [Lyu et al. 2024](https://pmc.ncbi.nlm.nih.gov/articles/PMC11527344/).

## Connectome counts and evidence status

The delivered source workbook includes Male CNS v1.0 counts and records a query date of 2026-10-22 for some entries. This turn did **not** repeat a live neuPrint/Male CNS query. Therefore all numeric counts are labeled as claims reported in the supplied workbook, not independently verified results. The workbook itself mixes cell-type summary metrics and sums over multiple cell-pair edges; do not treat them as interchangeable, as individual-pair counts, or as SNN weights. The official Male CNS site provides interactive neuPrint access and downloadable connectivity tables: [Male CNS Explore](https://male-cns.janelia.org/explore/), [Male CNS Download](https://male-cns.janelia.org/download/).

A connection in an EM connectome indicates an anatomical synaptic record under that dataset’s annotations and thresholds. It does not by itself establish physiological sign, functional effect, behavior, or model weight. Missing or blank counts are not evidence of zero connectivity.

## Scope and limitations

- A navigation-inspired circuit can motivate heading, vector and steering modules; the mapping from real-world route attributes to those variables is an engineering abstraction.
- Biological cell types are populations with subtypes and hemispheric organization. A single model node is a simplification.
- Dataset, release, annotation, confidence threshold, cell-type labels and incomplete tracing can change connectivity summaries.
- A reproducible route choice does not establish biological validity. Biological modules need separate behavioral/physiological validation.

## Sources

- Green et al. (2021), *The neuroanatomical ultrastructure and function of a biological ring attractor*, https://pmc.ncbi.nlm.nih.gov/articles/PMC8356802/
- Franconville et al. (2018), *Building a functional connectome of the Drosophila central complex*, https://elifesciences.org/articles/37017
- Lu et al. (2022), *Transforming representations of movement from body- to world-centric space*, https://www.nature.com/articles/s41586-021-04191-x
- Hulse et al. (2024), *Converting an allocentric goal into an egocentric steering signal*, https://www.nature.com/articles/s41586-023-07006-3
- Lyu et al. (2024), *Continuous integration of heading and goal directions guides steering*, https://pmc.ncbi.nlm.nih.gov/articles/PMC11527344/
