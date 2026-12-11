"""
OpenRouteService API Integration Module
Drosophila-Inspired Sustainable Route Selection Project

Provides route alternatives, step-level geometry/bearings, clearly labelled CO2
estimates, and baseline identification for bio-inspired route selection.
"""

import os
import math
import json
import logging
from datetime import datetime, timezone
from typing import List, Dict, Any, Optional, Tuple, Union
from pathlib import Path
import requests
import pandas as pd
from dotenv import load_dotenv, find_dotenv

# Logger configuration
logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger("OpenRouteService")

# Robust .env file loading (searches cwd, parent directories, and package root)
_env_path = find_dotenv(usecwd=True)
if not _env_path:
    for candidate in [
        Path.cwd() / ".env",
        Path(__file__).resolve().parent / ".env",
        Path(__file__).resolve().parents[1] / ".env",
        Path(__file__).resolve().parents[2] / ".env",
        Path(__file__).resolve().parents[3] / ".env",
    ]:
        if candidate.exists():
            _env_path = str(candidate)
            break
if _env_path:
    load_dotenv(_env_path)


class OpenRouteServiceClient:
    """Client for OpenRouteService Directions and Geocoding APIs."""

    BASE_URL = "https://api.heigit.org"

    # Sourced Emission Factors: European Commission, COM(2024) 122 final, Table 3.
    # Converted from g CO2 / km to kg CO2 / km (divided by 1000).
    EMISSION_FACTORS = {
        # Real-World Driving Emissions (kg CO2/km)
        "passenger_car_default": 0.1803,       # Gasoline + diesel combined fleet average (180.3 g/km)
        "petrol": 0.1798,                      # Gasoline (179.8 g/km)
        "diesel": 0.1810,                      # Diesel (181.0 g/km)
        "petrol_diesel_combined": 0.1803,      # Combined gasoline + diesel (180.3 g/km)
        "phev_petrol": 0.1359,                 # Plug-in hybrid (PHEV) gasoline (135.9 g/km)
        "phev_diesel": 0.1533,                 # Plug-in hybrid (PHEV) diesel (153.3 g/km)
        "phev_combined": 0.1394,               # Plug-in hybrid (PHEV) combined (139.4 g/km)
        # WLTP Laboratory Test Emissions (kg CO2/km)
        "petrol_wltp": 0.1453,                 # Gasoline WLTP (145.3 g/km)
        "diesel_wltp": 0.1532,                 # Diesel WLTP (153.2 g/km)
        "petrol_diesel_combined_wltp": 0.1488, # Combined WLTP (148.8 g/km)
        "phev_petrol_wltp": 0.0402,            # PHEV gasoline WLTP (40.2 g/km)
        "phev_diesel_wltp": 0.0372,            # PHEV diesel WLTP (37.2 g/km)
        "phev_combined_wltp": 0.0396,          # PHEV combined WLTP (39.6 g/km)
    }

    # EMEP/EEA Guidebook 2023, Update 2026, Table 3-12 (Tier 1):
    # ultimate CO2 in kg per kg of fuel. These factors do NOT provide fuel
    # consumption; route emissions still need fuel mass by step.
    EEA_TIER1_CO2_KG_PER_KG_FUEL = {
        "petrol": 3.168,
        "diesel": 3.180,
        "lpg": 3.031,
        "cng": 2.749,
        "lng": 2.749,
        "e5": 3.063,
        "e10": 2.964,
        "e85": 2.026,
        "etbe11": 3.094,
        "etbe22": 3.021,
    }
    EEA_TIER1_SOURCE = (
        "EMEP/EEA air pollutant emission inventory guidebook 2023, Update 2026, "
        "1.A.3.b.i-iv, Table 3-12 (Tier 1 fuel CO2 factors); "
        "https://copert.emisia.com/wp-content/uploads/2026/09/1.A.3.b.i-iv-Road-transport-June-2026.pdf"
    )
    EEA_TIER1_VERSION = "EMEP_EEA_2023_Update_2026_Tier1_Table_3-12"

    # Selected project vehicle. Manufacturer WLTP values and independent
    # constant-speed road-test values are kept separate by source and model year.
    VEHICLE_PROFILES = {
        "golf_1_5_etsi_150ps_rline_dsg_2026": {
            "name": "Volkswagen Golf 1.5 eTSI 150 PS R-Line DSG",
            "model_year": 2026,
            "fuel": "petrol",
            "powertrain": "48 V mild hybrid",
            "combined_wltp_consumption_l_100km": 5.4,
            "combined_wltp_co2_g_km": 123.0,
            "wltp_source": "Doğuş Otomotiv 2026 model page (as documented in vehicle profile PDF)",
            "speed_test_model_year": 2025,
            "speed_test_source": "1001cars independent road test, 20 March 2025",
            "speed_test_consumption_l_100km": {90: 4.1, 120: 5.8, 140: 6.9},
        }
    }

    # Legacy project-only speed proxy. It is NOT a COPERT or EMEP/EEA curve.
    # Retained only for backward compatibility until IE1 supplies a vehicle/fuel
    # consumption model that can be used with the official fuel-based factors.
    SPEED_EMISSION_MULTIPLIERS = [
        (10, 1.70),   # 0 - 10 km/h: congested urban / idling [ASSUMPTION]
        (20, 1.35),   # 10 - 20 km/h: dense urban traffic [ASSUMPTION]
        (35, 1.10),   # 20 - 35 km/h: urban free flow [ASSUMPTION]
        (50, 0.90),   # 35 - 50 km/h: arterial road [ASSUMPTION]
        (70, 0.82),   # 50 - 70 km/h: rural / bypass optimum [ASSUMPTION]
        (90, 0.88),   # 70 - 90 km/h: standard highway [ASSUMPTION]
        (110, 1.05),  # 90 - 110 km/h: motorway [ASSUMPTION]
        (130, 1.28),  # 110 - 130 km/h: fast motorway (aerodynamic drag) [ASSUMPTION]
        (160, 1.55),  # >130 km/h: very high speed [ASSUMPTION]
    ]

    def __init__(self, api_key: Optional[str] = None, snapshot_dir: Optional[Union[str, Path]] = None):
        """Initialize the client using the provided key or 'openrouter_key' from .env."""
        self.api_key = (
            api_key
            or os.getenv("openrouter_key")
            or os.getenv("OPENROUTER_KEY")
            or os.getenv("openrouteservice_key")
            or os.getenv("OPENROUTESERVICE_KEY")
        )

        if not self.api_key or not self.api_key.strip():
            logger.warning("API key not found. Please set 'openrouter_key' in your .env file.")

        self.snapshot_dir = Path(snapshot_dir) if snapshot_dir else Path(__file__).resolve().parent / "snapshots"

    @property
    def headers(self) -> Dict[str, str]:
        """Return authorization and content headers for API requests."""
        return {
            "Authorization": self.api_key or "",
            "Content-Type": "application/json; charset=utf-8",
            "Accept": "application/json, application/geo+json; charset=utf-8"
        }

    def geocode(self, query: str, limit: int = 1) -> Optional[Tuple[float, float]]:
        """Resolve a place name into (longitude, latitude) coordinates using Pelias geocoder."""
        if not self.api_key:
            raise ValueError("API key is not configured. Set 'openrouter_key' in .env.")

        url = f"{self.BASE_URL}/pelias/v1/search"
        params = {"api_key": self.api_key, "text": query, "size": limit}

        response = requests.get(url, params=params, timeout=10)
        response.raise_for_status()
        features = response.json().get("features", [])

        if features:
            coords = features[0]["geometry"]["coordinates"]
            logger.info(f"Geocoded '{query}' -> lon={coords[0]}, lat={coords[1]}")
            return (float(coords[0]), float(coords[1]))

        logger.warning(f"No geocoding results found for '{query}'")
        return None

    def get_directions_raw(
        self,
        coordinates: List[List[float]],
        profile: str = "driving-car",
        alternative_routes: Optional[Dict[str, Any]] = None,
        units: str = "km",
        language: str = "en",
        save_snapshot: bool = True
    ) -> Dict[str, Any]:
        """Send a directions request to ORS and return the raw GeoJSON response with retrieved_at timestamp."""
        if not self.api_key:
            raise ValueError("API key is not configured. Set 'openrouter_key' in .env.")

        url = f"{self.BASE_URL}/openrouteservice/v2/directions/{profile}/geojson"
        body: Dict[str, Any] = {
            "coordinates": coordinates,
            "instructions": True,
            "geometry": True,
            "units": units,
            "language": language
        }
        if alternative_routes:
            body["alternative_routes"] = alternative_routes

        retrieved_at = datetime.now(timezone.utc).isoformat()
        response = requests.post(url, json=body, headers=self.headers, timeout=15)
        if response.status_code in (401, 403):
            raise PermissionError(f"Authentication failed (HTTP {response.status_code}). Check your API key.")
        if response.status_code == 429:
            raise RuntimeError("API rate limit exceeded (HTTP 429).")
        if response.status_code != 200:
            raise RuntimeError(f"ORS API error (HTTP {response.status_code}): {response.text}")

        data = response.json()
        data["_metadata"] = {
            "retrieved_at": retrieved_at,
            "profile": profile,
            "coordinates": coordinates,
            "alternative_routes_requested": alternative_routes
        }

        # Save raw snapshot for reproducibility (I4)
        if save_snapshot:
            self._save_raw_snapshot(data, coordinates)

        return data

    def _save_raw_snapshot(self, data: Dict[str, Any], coordinates: List[List[float]]) -> None:
        """Save raw API JSON response to disk for reproducible offline experiments."""
        try:
            self.snapshot_dir.mkdir(parents=True, exist_ok=True)
            timestamp_str = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
            c_tag = f"{coordinates[0][0]:.3f}_{coordinates[0][1]:.3f}_to_{coordinates[1][0]:.3f}_{coordinates[1][1]:.3f}"
            snap_path = self.snapshot_dir / f"ors_raw_{timestamp_str}_{c_tag}.json"
            with open(snap_path, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            logger.debug(f"Saved raw snapshot to {snap_path}")
        except Exception as e:
            logger.warning(f"Could not save raw snapshot: {e}")

    @staticmethod
    def calculate_bearing(coord1: List[float], coord2: List[float]) -> float:
        """Calculate the compass bearing in degrees (0-360°) from coord1 [lon, lat] to coord2 [lon, lat]."""
        lon1, lat1 = math.radians(coord1[0]), math.radians(coord1[1])
        lon2, lat2 = math.radians(coord2[0]), math.radians(coord2[1])

        d_lon = lon2 - lon1
        x = math.sin(d_lon) * math.cos(lat2)
        y = math.cos(lat1) * math.sin(lat2) - (math.sin(lat1) * math.cos(lat2) * math.cos(d_lon))

        return round((math.degrees(math.atan2(x, y)) + 360) % 360, 2)

    @classmethod
    def get_speed_multiplier(cls, speed_kmh: float) -> float:
        """Return the legacy project speed multiplier (not an official COPERT curve)."""
        if speed_kmh <= 0:
            return 1.70  # idling / stopped
        for max_speed, mult in cls.SPEED_EMISSION_MULTIPLIERS:
            if speed_kmh <= max_speed:
                return mult
        return 1.55

    @classmethod
    def calculate_step_co2(
        cls,
        distance_km: float,
        duration_sec: float,
        vehicle_type: str = "passenger_car_default",
        use_speed_dependent: bool = False,
        fuel_consumption_kg: Optional[float] = None,
        fuel: Optional[str] = None,
    ) -> float:
        """
        Calculate step CO2.

        When fuel mass and fuel type are supplied, use the official EMEP/EEA
        Tier 1 fuel-carbon factor. Otherwise retain the old per-km estimate;
        its optional speed multiplier is a project placeholder, not COPERT.
        """
        if fuel_consumption_kg is not None:
            if fuel is None or fuel.lower() not in cls.EEA_TIER1_CO2_KG_PER_KG_FUEL:
                raise ValueError(
                    "A supported fuel is required with fuel_consumption_kg. "
                    f"Valid fuels: {list(cls.EEA_TIER1_CO2_KG_PER_KG_FUEL)}"
                )
            if fuel_consumption_kg < 0:
                raise ValueError("fuel_consumption_kg cannot be negative")
            factor = cls.EEA_TIER1_CO2_KG_PER_KG_FUEL[fuel.lower()]
            return round(fuel_consumption_kg * factor, 4)

        if vehicle_type not in cls.EMISSION_FACTORS:
            raise ValueError(
                f"Unknown vehicle_type '{vehicle_type}'. Valid types: {list(cls.EMISSION_FACTORS.keys())}"
            )

        base_factor = cls.EMISSION_FACTORS[vehicle_type]

        if use_speed_dependent and duration_sec > 0:
            speed_kmh = (distance_km / (duration_sec / 3600.0))
            multiplier = cls.get_speed_multiplier(speed_kmh)
            return round(distance_km * base_factor * multiplier, 4)
        else:
            return round(distance_km * base_factor, 4)

    @classmethod
    def calculate_vehicle_step_metrics(
        cls,
        distance_km: float,
        speed_kmh: float,
        vehicle_profile: str = "golf_1_5_etsi_150ps_rline_dsg_2026",
    ) -> Dict[str, Any]:
        """Estimate fuel and CO2 for the selected vehicle without inventing speed data.

        Exact measured road-test speeds use their independent-test consumption.
        Other speeds fall back to the manufacturer's combined WLTP average;
        no interpolation or extrapolation is performed. CO2 uses the combined
        WLTP g/km figure and is therefore not presented as speed-specific CO2.
        """
        if vehicle_profile not in cls.VEHICLE_PROFILES:
            raise ValueError(
                f"Unknown vehicle_profile '{vehicle_profile}'. "
                f"Valid profiles: {list(cls.VEHICLE_PROFILES)}"
            )
        if distance_km < 0 or not math.isfinite(distance_km):
            raise ValueError("distance_km must be a finite non-negative number")
        if speed_kmh < 0 or not math.isfinite(speed_kmh):
            raise ValueError("speed_kmh must be a finite non-negative number")

        vehicle = cls.VEHICLE_PROFILES[vehicle_profile]
        measured = vehicle["speed_test_consumption_l_100km"]
        measured_speed = int(round(speed_kmh))
        if abs(speed_kmh - measured_speed) < 0.01 and measured_speed in measured:
            consumption = measured[measured_speed]
            consumption_source = vehicle["speed_test_source"]
            consumption_type = "independent_speed_test"
        else:
            consumption = vehicle["combined_wltp_consumption_l_100km"]
            consumption_source = vehicle["wltp_source"]
            consumption_type = "combined_wltp_fallback"

        fuel_litres = distance_km * consumption / 100.0
        co2_kg = distance_km * vehicle["combined_wltp_co2_g_km"] / 1000.0
        return {
            "fuel_consumption_l": round(fuel_litres, 4),
            "fuel_consumption_l_100km": consumption,
            "fuel_consumption_source": consumption_source,
            "fuel_consumption_type": consumption_type,
            "co2_kg": round(co2_kg, 4),
            "co2_method": "combined_wltp_g_per_km",
            "co2_source": vehicle["wltp_source"],
        }

    def parse_routes(
        self,
        geojson_data: Dict[str, Any],
        origin_name: str = "Origin",
        destination_name: str = "Destination",
        vehicle_type: str = "passenger_car_default",
        use_speed_dependent_co2: bool = False,
        vehicle_profile: str = "golf_1_5_etsi_150ps_rline_dsg_2026",
    ) -> List[Dict[str, Any]]:
        """
        Parse raw ORS GeoJSON into structured dictionaries containing step-level
        geometry, bearings, destination angles, and CO2 estimates.
        """
        if vehicle_type not in self.EMISSION_FACTORS:
            raise ValueError(
                f"Unknown vehicle_type '{vehicle_type}'. Valid types: {list(self.EMISSION_FACTORS.keys())}"
            )

        if vehicle_profile not in self.VEHICLE_PROFILES:
            raise ValueError(
                f"Unknown vehicle_profile '{vehicle_profile}'. "
                f"Valid profiles: {list(self.VEHICLE_PROFILES)}"
            )

        parsed_routes = []
        features = geojson_data.get("features", [])
        retrieved_at = geojson_data.get("_metadata", {}).get("retrieved_at", datetime.now(timezone.utc).isoformat())

        for idx, feature in enumerate(features):
            route_id = f"R{idx + 1}"
            props = feature.get("properties", {})
            summary = props.get("summary", {})
            segments = props.get("segments", [])
            coords = feature.get("geometry", {}).get("coordinates", [])

            if not coords:
                continue

            destination_coord = coords[-1]
            origin_coord = coords[0]

            distance_km = round(summary.get("distance", 0.0), 3)
            duration_sec = round(summary.get("duration", 0.0), 1)
            duration_min = round(duration_sec / 60.0, 2)
            initial_heading = self.calculate_bearing(coords[0], coords[1]) if len(coords) >= 2 else 0.0
            overall_destination_bearing = self.calculate_bearing(origin_coord, destination_coord)

            # Step-level parsing with alignment to geometry_coords via way_points (I3)
            parsed_steps = []
            total_step_co2 = 0.0

            source_steps = [
                step
                for seg in segments
                for step in seg.get("steps", [])
            ]
            fuel_data_flags = [step.get("fuel_consumption_kg") is not None for step in source_steps]
            if any(fuel_data_flags) and not all(fuel_data_flags):
                raise ValueError(
                    f"Route {route_id} has fuel consumption for only some steps. "
                    "Provide fuel mass and fuel type for every step, or none."
                )
            use_official_fuel_method = bool(fuel_data_flags) and all(fuel_data_flags)
            if use_official_fuel_method and any(not step.get("fuel") for step in source_steps):
                raise ValueError(
                    f"Route {route_id} has fuel consumption but is missing fuel type on a step."
                )

            if segments:
                for seg in segments:
                    for step_idx, step in enumerate(seg.get("steps", [])):
                        step_dist_km = round(step.get("distance", 0.0), 4)
                        step_dur_sec = round(step.get("duration", 0.0), 2)
                        way_points = step.get("way_points", [0, 0])

                        # Geometry slice corresponding to this step
                        wp_start, wp_end = way_points[0], way_points[1]
                        step_coords = coords[wp_start : wp_end + 1]

                        # Calculate segment heading theta_i
                        if len(step_coords) >= 2:
                            step_heading_deg = self.calculate_bearing(step_coords[0], step_coords[-1])
                        elif wp_end < len(coords) - 1:
                            step_heading_deg = self.calculate_bearing(coords[wp_start], coords[wp_start + 1])
                        else:
                            step_heading_deg = initial_heading

                        # Calculate goal bearing g_i from step start to destination
                        step_start_coord = coords[wp_start] if wp_start < len(coords) else origin_coord
                        step_goal_bearing_deg = self.calculate_bearing(step_start_coord, destination_coord)

                        # Step-level average speed (km/h)
                        step_speed_kmh = (
                            round(step_dist_km / (step_dur_sec / 3600.0), 2)
                            if step_dur_sec > 0 else 0.0
                        )

                        # Vehicle-specific fuel estimate and WLTP-based CO2 estimate.
                        vehicle_metrics = self.calculate_vehicle_step_metrics(
                            distance_km=step_dist_km,
                            speed_kmh=step_speed_kmh,
                            vehicle_profile=vehicle_profile,
                        )
                        step_co2 = vehicle_metrics["co2_kg"]
                        total_step_co2 += step_co2

                        parsed_steps.append({
                            "step_index": step_idx,
                            "instruction": step.get("instruction", ""),
                            "name": step.get("name", ""),
                            "type": step.get("type", 0),
                            "distance_km": step_dist_km,
                            "duration_sec": step_dur_sec,
                            "duration_min": round(step_dur_sec / 60.0, 2),
                            "speed_kmh": step_speed_kmh,
                            "way_points": way_points,
                            "heading_deg": step_heading_deg,            # theta_i
                            "goal_bearing_deg": step_goal_bearing_deg,  # g_i
                            "fuel_consumption_l": vehicle_metrics["fuel_consumption_l"],
                            "fuel_consumption_l_100km": vehicle_metrics["fuel_consumption_l_100km"],
                            "fuel_consumption_source": vehicle_metrics["fuel_consumption_source"],
                            "fuel_consumption_type": vehicle_metrics["fuel_consumption_type"],
                            "estimated_co2_kg": step_co2,
                            "co2_method": vehicle_metrics["co2_method"],
                            "step_coords_count": len(step_coords)
                        })

            estimated_co2_total = round(total_step_co2, 3)

            parsed_routes.append({
                "route_id": route_id,
                "origin": origin_name,
                "destination": destination_name,
                "origin_coords": origin_coord,
                "destination_coords": destination_coord,
                "distance_km": distance_km,
                "duration_min": duration_min,
                "duration_sec": duration_sec,
                "mean_speed_kmh": round(distance_km / (duration_sec / 3600.0), 2) if duration_sec > 0 else 0.0,
                "estimated_co2_kg": estimated_co2_total,
                "initial_heading_deg": initial_heading,
                "destination_bearing_deg": overall_destination_bearing,
                "total_points": len(coords),
                "steps_count": len(parsed_steps),
                "steps": parsed_steps,
                "geometry_coords": coords,
                "retrieved_at": retrieved_at,
                "data_source": "OpenRouteService (OpenStreetMap)",
                "vehicle_profile": vehicle_profile,
                "vehicle_name": self.VEHICLE_PROFILES[vehicle_profile]["name"],
                "fuel_consumption_l": round(sum(step["fuel_consumption_l"] for step in parsed_steps), 4),
                "fuel_consumption_method": "measured_speed_points_with_wltp_fallback_no_interpolation",
                "co2_model": "combined_wltp_g_per_km",
                "co2_source": self.VEHICLE_PROFILES[vehicle_profile]["wltp_source"],
            })

        return parsed_routes

    def get_alternative_routes(
        self,
        start: Union[str, List[float], Tuple[float, float]],
        end: Union[str, List[float], Tuple[float, float]],
        target_alternatives: int = 3,
        profile: str = "driving-car",
        vehicle_type: str = "passenger_car_default",
        weight_factor: float = 1.4,
        share_factor: float = 0.5,
        use_speed_dependent_co2: bool = False,
        dedup_threshold: float = 0.01,
        vehicle_profile: str = "golf_1_5_etsi_150ps_rline_dsg_2026",
    ) -> List[Dict[str, Any]]:
        """
        Fetch, parse, and return alternative routes between origin and destination.
        Applies a tightened share_factor and filters out near-duplicate candidates (< 1% diff).
        """
        if isinstance(start, str):
            origin_name = start
            start_coords = self.geocode(start)
            if not start_coords:
                raise ValueError(f"Could not resolve start address: {start}")
        else:
            start_coords = (float(start[0]), float(start[1]))
            origin_name = f"{start_coords[1]:.4f}, {start_coords[0]:.4f}"

        if isinstance(end, str):
            destination_name = end
            end_coords = self.geocode(end)
            if not end_coords:
                raise ValueError(f"Could not resolve end address: {end}")
        else:
            end_coords = (float(end[0]), float(end[1]))
            destination_name = f"{end_coords[1]:.4f}, {end_coords[0]:.4f}"

        raw_geojson = self.get_directions_raw(
            coordinates=[[start_coords[0], start_coords[1]], [end_coords[0], end_coords[1]]],
            profile=profile,
            alternative_routes={"target_count": target_alternatives, "weight_factor": weight_factor, "share_factor": share_factor},
            units="km"
        )

        routes = self.parse_routes(
            raw_geojson,
            origin_name,
            destination_name,
            vehicle_type=vehicle_type,
            use_speed_dependent_co2=use_speed_dependent_co2,
            vehicle_profile=vehicle_profile,
        )

        # Filter out near-identical duplicate candidates (< 1% distance and < 1% duration diff)
        distinct_routes: List[Dict[str, Any]] = []
        for r in routes:
            is_dup = False
            for existing in distinct_routes:
                d_base = max(1e-3, min(r["distance_km"], existing["distance_km"]))
                t_base = max(1e-3, min(r["duration_min"], existing["duration_min"]))
                d_rel = abs(r["distance_km"] - existing["distance_km"]) / d_base
                t_rel = abs(r["duration_min"] - existing["duration_min"]) / t_base
                if d_rel < dedup_threshold and t_rel < dedup_threshold:
                    logger.info(
                        f"Pruned near-duplicate route {r['route_id']} (d_diff={d_rel*100:.2f}%, t_diff={t_rel*100:.2f}%) "
                        f"in favor of {existing['route_id']}."
                    )
                    is_dup = True
                    break
            if not is_dup:
                distinct_routes.append(r)

        # Re-index remaining distinct routes as R1, R2, R3...
        for idx, r in enumerate(distinct_routes):
            r["route_id"] = f"R{idx + 1}"

        # Log distinct alternatives received (I7)
        logger.info(
            f"Query {origin_name} -> {destination_name}: requested {target_alternatives} alternatives, "
            f"received {len(routes)} raw -> {len(distinct_routes)} distinct routes after deduplication."
        )

        return distinct_routes

    @staticmethod
    def identify_baselines(routes: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Identify shortest, fastest, and lowest-CO2 baseline routes and compute tradeoffs."""
        if not routes:
            return {}

        shortest = min(routes, key=lambda r: r["distance_km"])
        fastest = min(routes, key=lambda r: r["duration_min"])
        lowest_co2 = min(routes, key=lambda r: r["estimated_co2_kg"])

        tradeoffs = []
        for r in routes:
            d_diff = ((r["distance_km"] - shortest["distance_km"]) / shortest["distance_km"]) * 100.0 if shortest["distance_km"] > 0 else 0.0
            t_diff = ((r["duration_min"] - fastest["duration_min"]) / fastest["duration_min"]) * 100.0 if fastest["duration_min"] > 0 else 0.0
            c_diff = ((r["estimated_co2_kg"] - lowest_co2["estimated_co2_kg"]) / lowest_co2["estimated_co2_kg"]) * 100.0 if lowest_co2["estimated_co2_kg"] > 0 else 0.0

            tradeoffs.append({
                "route_id": r["route_id"],
                "distance_km": r["distance_km"],
                "distance_diff_pct": round(d_diff, 2),
                "duration_min": r["duration_min"],
                "travel_time_diff_pct": round(t_diff, 2),
                "estimated_co2_kg": r["estimated_co2_kg"],
                "co2_diff_pct": round(c_diff, 2),
                "is_shortest": r["route_id"] == shortest["route_id"],
                "is_fastest": r["route_id"] == fastest["route_id"],
                "is_lowest_co2": r["route_id"] == lowest_co2["route_id"]
            })

        return {
            "shortest_route_id": shortest["route_id"],
            "fastest_route_id": fastest["route_id"],
            "lowest_co2_route_id": lowest_co2["route_id"],
            "tradeoff_analysis": tradeoffs
        }

    @staticmethod
    def to_dataframe(routes: List[Dict[str, Any]], scenario_id: str = "S1", test_id: str = "T1") -> pd.DataFrame:
        """Convert a list of parsed routes into a pandas DataFrame matching project evaluation tables."""
        rows = [
            {
                "Scenario ID": scenario_id,
                "Test ID": test_id,
                "Route ID": r.get("route_id"),
                "Origin": r.get("origin"),
                "Destination": r.get("destination"),
                "Distance (km)": r.get("distance_km"),
                "Duration (min)": r.get("duration_min"),
                "Mean Speed (km/h)": r.get("mean_speed_kmh"),
                "Estimated CO2 (kg)": r.get("estimated_co2_kg"),
                "Initial Heading (deg)": r.get("initial_heading_deg"),
                "Destination Bearing (deg)": r.get("destination_bearing_deg"),
                "Steps Count": r.get("steps_count"),
                "Retrieved At": r.get("retrieved_at"),
                "Source": r.get("data_source")
            }
            for r in routes
        ]
        return pd.DataFrame(rows)

    @staticmethod
    def export_routes(routes: List[Dict[str, Any]], file_path: Union[str, Path], file_format: str = "json") -> None:
        """Export parsed routes to JSON, Excel, or CSV format."""
        path = Path(file_path)
        path.parent.mkdir(parents=True, exist_ok=True)

        if file_format.lower() == "json":
            with open(path, "w", encoding="utf-8") as f:
                json.dump(routes, f, ensure_ascii=False, indent=2)
        elif file_format.lower() in ("excel", "xlsx"):
            OpenRouteServiceClient.to_dataframe(routes).to_excel(path, index=False)
        elif file_format.lower() == "csv":
            OpenRouteServiceClient.to_dataframe(routes).to_csv(path, index=False, encoding="utf-8-sig")
        else:
            raise ValueError(f"Unsupported file format: {file_format}")


# Convenient alias
OpenRouteService = OpenRouteServiceClient


if __name__ == "__main__":
    print("\n=== Drosophila-Inspired Sustainable Route Selection ===")
    client = OpenRouteServiceClient()

    start = input("Type source destination (e.g., Kadıköy, İstanbul): ").strip() or "Kadıköy, İstanbul"
    end = input("Type target destination (e.g., Beşiktaş, İstanbul): ").strip() or "Beşiktaş, İstanbul"

    try:
        routes = client.get_alternative_routes(start=start, end=end, target_alternatives=3)

        df = client.to_dataframe(routes, scenario_id="S1", test_id="T1")
        display_cols = ["Route ID", "Distance (km)", "Duration (min)", "Estimated CO2 (kg)", "Initial Heading (deg)", "Destination Bearing (deg)"]
        print("\nCandidate Routes:")
        print(df[display_cols].to_string(index=False))

        baselines = client.identify_baselines(routes)
        print("\nBaseline Methods:")
        print(f"• Shortest Route: {baselines['shortest_route_id']}")
        print(f"• Fastest Route: {baselines['fastest_route_id']}")
        print(f"• Lowest CO2 Route: {baselines['lowest_co2_route_id']}\n")

    except Exception as err:
        print(f"\nError during route query: {err}")
