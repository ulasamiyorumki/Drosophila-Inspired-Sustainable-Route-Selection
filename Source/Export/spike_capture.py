"""Read-only instrumentation wrapper for M2 spike raster capture."""
from __future__ import annotations

from typing import Any


POPULATION_GROUPS = {
    "E-PG": ("epg",), "P-EN": ("pen_cw", "pen_ccw"), "Delta7": ("delta7",),
    "FC2": ("fc2",), "hDeltaB": ("hdelta_b",), "PFL3": ("pfl3_r", "pfl3_l"),
    "PFL2": ("pfl2",), "DNa02": ("dna02",), "DNa03": ("dna03",),
}


def evaluate_with_spikes(model: Any, route: dict[str, Any]) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    """Call the original route evaluator while only observing returned spike arrays."""
    population_class = type(model.epg)
    original_class_step = population_class.step
    original_window = model._window
    captured: list[dict[str, Any]] = []
    current: dict[str, Any] | None = None
    ticks: dict[int, int] = {}
    pop_to_classes: dict[int, list[str]] = {}

    def observed_step(pop_self: Any, current_input: Any, dt_s: float):
        nonlocal current
        spikes = original_class_step(pop_self, current_input, dt_s)
        classes = pop_to_classes.get(id(pop_self), ())
        if current is not None and classes:
            tick = ticks.get(id(pop_self), 0)
            for cls in classes:
                indices = [int(i) for i, value in enumerate(spikes) if value]
                current["counts"][cls] += len(indices)
                current["times_ms"][cls].extend([round(tick * dt_s * 1000.0, 3)] * len(indices))
                current["unit_indices"][cls].extend(indices)
            ticks[id(pop_self)] = tick + 1
        return spikes

    def observed_window(*args, **kwargs):
        nonlocal current, ticks, pop_to_classes
        step_index = len(captured)
        # M2 resets its populations at route evaluation start, so refresh the
        # identity map after that reset and before observing this step window.
        pop_to_classes = {}
        for class_name, attrs in POPULATION_GROUPS.items():
            for attr in attrs:
                pop = getattr(model, attr)
                pop_to_classes.setdefault(id(pop), []).append(class_name)
        current = {"step_idx": step_index, "counts": {k: 0 for k in POPULATION_GROUPS},
                   "times_ms": {k: [] for k in POPULATION_GROUPS},
                   "unit_indices": {k: [] for k in POPULATION_GROUPS}}
        ticks = {}
        result = original_window(*args, **kwargs)
        captured.append(current)
        current = None
        return result

    population_class.step = observed_step
    model._window = observed_window
    try:
        result = model.evaluate_route(route)
    finally:
        population_class.step = original_class_step
        model._window = original_window
    return result, captured
