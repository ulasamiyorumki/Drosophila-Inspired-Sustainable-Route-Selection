# Dashboard data contract 0.1

The dashboard consumes one JSON document per genuine saved ORS response. Coordinates use `[longitude, latitude]`, matching GeoJSON. Unknown fields must be ignored so the contract can grow without breaking readers.

## Model wording

- **M2-v2**: an exploratory, deterministic LIF spiking prototype with nine named neuron-class populations: E-PG, P-EN, Δ7, FC2, hΔB, PFL3, PFL2, DNa02, DNa03.
- The **decision path has eight classes**. hΔB is simulated and recorded in parallel but is **not** part of the decision score.
- Per ORS route step the network runs 24 time steps x 5 ms = 120 ms. The route score is the duration-weighted mean of the step outputs; the route with the lowest score is selected. If the best two scores are within 2 %, the result is flagged as a **tie** (the code picks by route id, which is not a meaningful preference).
- Distance and CO2 do **not** enter the score. They are evaluation metrics only.
- The model is **not biologically validated** and its results so far are **exploratory** (development scenarios, no independent test set yet).

## Field notes

`retrieved_at` is copied from ORS snapshot metadata. Step speeds are computed from step distance and duration; they are not measured or live traffic speeds. CO2 is an estimate; the `co2_method` value comes directly from the existing API parser. The exporter does not invent missing values. `null` means unavailable. Spike recording observes the model's existing spike arrays and checks that the score remains identical.

Baselines B1–B5 were reviewed against the earlier baseline implementation before being placed in `Source/Evaluation/`: shortest distance, fastest duration, lowest estimated CO2, seeded random (seed 42), and time-weighted mean absolute circular heading-to-goal error. All routes use the same input snapshot.

Examples in `examples/` are genuine saved ORS responses, not synthetic routes. Kağıthane–Mecidiyeköy is included as requested.
