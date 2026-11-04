"""
Comparison Model M0: Weighted-Cost SNN (LIF with Winner-Take-All)
Drosophila-Inspired Sustainable Route Selection Project

Role: Artificial comparison baseline (NOT a biological model).
Behaves like a normalized weighted-sum cost selector implemented via competing
Leaky Integrate-and-Fire (LIF) units with lateral inhibition.

Used to evaluate whether the biological CX steering model (M1) differs from a
conventional multi-criteria cost-optimizing SNN.
"""

from typing import List, Dict, Any, Optional
import numpy as np


class WeightedCostSNN:
    """
    Comparison SNN model (M0).
    Maps normalized route attributes (distance, travel time, CO2) to input currents
    and simulates competing LIF units with lateral inhibition to select a route.
    """

    def __init__(
        self,
        weight_distance: float = 0.35,
        weight_duration: float = 0.35,
        weight_co2: float = 0.30,
        tau_m: float = 0.02,
        v_thresh: float = 1.0,
        noise_std: float = 0.01,
        seed: Optional[int] = 42
    ):
        """
        Initialize the weighted-cost SNN.
        
        Weights are explicit engineering modeling parameters [assumption],
        NOT sourced from connectome or fly biology.
        """
        total_w = weight_distance + weight_duration + weight_co2
        self.w_dist = weight_distance / total_w
        self.w_dur = weight_duration / total_w
        self.w_co2 = weight_co2 / total_w

        self.tau_m = tau_m
        self.v_thresh = v_thresh
        self.noise_std = noise_std
        self.seed = seed

    def normalize_features(self, routes: List[Dict[str, Any]]) -> List[Dict[str, float]]:
        """Normalize distance, duration, and CO2 across candidate routes to range [0.0, 1.0]."""
        dists = [r["distance_km"] for r in routes]
        durs = [r["duration_min"] for r in routes]
        co2s = [r["estimated_co2_kg"] for r in routes]

        min_d, max_d = min(dists), max(dists)
        min_t, max_t = min(durs), max(durs)
        min_c, max_c = min(co2s), max(co2s)

        span_d = (max_d - min_d) if max_d > min_d else 1.0
        span_t = (max_t - min_t) if max_t > min_t else 1.0
        span_c = (max_c - min_c) if max_c > min_c else 1.0

        normalized = []
        for r in routes:
            norm_d = (r["distance_km"] - min_d) / span_d
            norm_t = (r["duration_min"] - min_t) / span_t
            norm_c = (r["estimated_co2_kg"] - min_c) / span_c

            # Weighted cost (lower is better, range [0, 1])
            cost = self.w_dist * norm_d + self.w_dur * norm_t + self.w_co2 * norm_c

            normalized.append({
                "route_id": r["route_id"],
                "norm_dist": norm_d,
                "norm_dur": norm_t,
                "norm_co2": norm_c,
                "weighted_cost": cost,
                # Input drive (higher drive for lower cost: I = 1.0 - cost + 0.5)
                "input_current": float(1.5 - cost)
            })

        return normalized

    def simulate_competition(
        self,
        routes: List[Dict[str, Any]],
        sim_time_sec: float = 0.5,
        dt: float = 0.001
    ) -> Dict[str, Any]:
        """
        Simulate mutually inhibiting LIF neurons corresponding to each route.
        The neuron with highest input drive (lowest weighted cost) spikes first.
        """
        norm_data = self.normalize_features(routes)
        n_routes = len(routes)
        currents = np.array([item["input_current"] for item in norm_data])

        rng = np.random.RandomState(self.seed)
        n_steps = int(round(sim_time_sec / dt))

        # LIF membrane potentials
        v = np.zeros(n_routes)
        first_spike_time = [None] * n_routes
        winner_idx = None

        for step in range(n_steps):
            t = step * dt
            noise = rng.normal(0, self.noise_std, size=n_routes)

            # dV/dt = (-V + I + noise) / tau_m
            dv = (-v + currents + noise) * (dt / self.tau_m)
            v += dv

            # Spiking check
            spiking = np.where(v >= self.v_thresh)[0]
            if len(spiking) > 0 and winner_idx is None:
                # First route to spike wins (Winner-Take-All)
                winner_idx = int(spiking[0])
                first_spike_time[winner_idx] = t
                break

        # Fallback if no spike reached within time: highest membrane potential
        if winner_idx is None:
            winner_idx = int(np.argmax(v))

        selected_route = routes[winner_idx]
        all_costs = {item["route_id"]: round(item["weighted_cost"], 4) for item in norm_data}

        return {
            "method_id": "M0",
            "method_name": "Weighted-Cost SNN (Comparison LIF/WTA)",
            "selected_route_id": selected_route["route_id"],
            "selected_route": selected_route,
            "score_value": norm_data[winner_idx]["weighted_cost"],
            "score_unit": "normalized_weighted_cost",
            "all_costs": all_costs,
            "weights": {
                "distance": self.w_dist,
                "duration": self.w_dur,
                "co2": self.w_co2
            },
            "seed": self.seed
        }

    def select_route(self, routes: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Convenience method matching M1 interface."""
        return self.simulate_competition(routes)


if __name__ == "__main__":
    print("Testing M0 Weighted-Cost SNN...")
    sample_routes = [
        {"route_id": "R1", "distance_km": 15.0, "duration_min": 25.0, "estimated_co2_kg": 2.5},
        {"route_id": "R2", "distance_km": 18.0, "duration_min": 20.0, "estimated_co2_kg": 2.8},
        {"route_id": "R3", "distance_km": 14.5, "duration_min": 35.0, "estimated_co2_kg": 2.9},
    ]
    model = WeightedCostSNN(seed=42)
    res = model.select_route(sample_routes)
    print("M0 Selected Route:", res["selected_route_id"], "Cost:", res["score_value"])
    print("All Costs:", res["all_costs"])
    print("M0 test completed successfully.")
