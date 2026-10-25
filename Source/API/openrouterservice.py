"""
OpenRouteService API Integration Module
Drosophila-Inspired Sustainable Route Selection Project

Provides route alternatives, distance, travel time, estimated CO2 emissions,
and compass heading calculations for bio-inspired route selection.
"""

import os
import math
import json
import logging
from typing import List, Dict, Any, Optional, Tuple, Union
from pathlib import Path
import requests
import pandas as pd
from dotenv import load_dotenv

# Logger
logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger("OpenRouteService")

# .env file loader
load_dotenv(Path(__file__).resolve().parents[2] / ".env")

class OpenRouteServiceClient:
    BASE_URL = "https://api.openrouteservice.org"

    # Kaynak: Avrupa Komisyonu, COM(2024) 122 final, Tablo 3.
    # Katsayılar kg CO2/km cinsindendir (g CO2/km değerleri 1000'e bölünerek dönüştürülmüştür).
    EMISSION_FACTORS = {
        # Gerçek Sürüş Değerleri (Real-World Driving Emissions - kg CO2/km)
        "passenger_car_default": 0.1803,          # Benzinli + dizel birleşik filo ortalaması (180.3 g/km)
        "petrol": 0.1798,                         # Benzinli (179.8 g/km)
        "diesel": 0.1810,                         # Dizel (181.0 g/km)
        "petrol_diesel_combined": 0.1803,         # Benzinli + dizel, birleşik (180.3 g/km)
        "phev_petrol": 0.1359,                    # Şarj edilebilir hibrit (PHEV), benzinli (135.9 g/km)
        "phev_diesel": 0.1533,                    # Şarj edilebilir hibrit (PHEV), dizel (153.3 g/km)
        "phev_combined": 0.1394,                  # Şarj edilebilir hibrit (PHEV), birleşik (139.4 g/km)

        # Türkçe anahtarlar (Gerçek Sürüş)
        "benzinli": 0.1798,
        "dizel": 0.1810,
        "benzinli_dizel_birlesik": 0.1803,
        "phev_benzinli": 0.1359,
        "phev_dizel": 0.1533,
        "phev_birlesik": 0.1394,

        # WLTP Laboratuvar Test Değerleri (WLTP CO2 - kg CO2/km)
        "petrol_wltp": 0.1453,                    # Benzinli WLTP (145.3 g/km)
        "diesel_wltp": 0.1532,                    # Dizel WLTP (153.2 g/km)
        "petrol_diesel_combined_wltp": 0.1488,    # Benzinli + dizel, birleşik WLTP (148.8 g/km)
        "phev_petrol_wltp": 0.0402,               # PHEV benzinli WLTP (40.2 g/km)
        "phev_diesel_wltp": 0.0372,               # PHEV dizel WLTP (37.2 g/km)
        "phev_combined_wltp": 0.0396,             # PHEV birleşik WLTP (39.6 g/km)

        # Türkçe anahtarlar (WLTP)
        "benzinli_wltp": 0.1453,
        "dizel_wltp": 0.1532,
        "benzinli_dizel_birlesik_wltp": 0.1488,
        "phev_benzinli_wltp": 0.0402,
        "phev_dizel_wltp": 0.0372,
        "phev_birlesik_wltp": 0.0396,

        # Geriye dönük uyumluluk takma adları (Backward-compatibility)
        "petrol_medium": 0.1798,
        "diesel_medium": 0.1810,
        "hybrid": 0.1394,
        "suv_heavy": 0.1900,
        "electric_grid_avg": 0.0500,
    }


    def __init__(self, api_key: str | None = None):
        self.api_key = api_key or os.getenv("openrouter_key")

        if not self.api_key or not self.api_key.strip():
            logger.warning("API key not found. Set 'openrouter_key' in the root .env file.")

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

        url = f"{self.BASE_URL}/geocode/search"
        params = {"api_key": self.api_key, "text": query, "size": limit}

        response = requests.get(url, params=params, timeout=10)
        response.raise_for_status()
        features = response.json().get("features", [])

        if features:
            coords = features[0]["geometry"]["coordinates"]
            return (float(coords[0]), float(coords[1]))

        logger.warning(f"No geocoding results found for '{query}'")
        return None

    def get_directions_raw(
        self,
        coordinates: List[List[float]],
        profile: str = "driving-car",
        alternative_routes: Optional[Dict[str, Any]] = None,
        units: str = "km",
        language: str = "en"
    ) -> Dict[str, Any]:
        """Send a directions request to ORS and return the raw GeoJSON response."""
        if not self.api_key:
            raise ValueError("API key is not configured. Set 'openrouter_key' in .env.")

        url = f"{self.BASE_URL}/v2/directions/{profile}/geojson"
        body: Dict[str, Any] = {
            "coordinates": coordinates,
            "instructions": True,
            "geometry": True,
            "units": units,
            "language": language
        }
        if alternative_routes:
            body["alternative_routes"] = alternative_routes

        response = requests.post(url, json=body, headers=self.headers, timeout=15)
        if response.status_code in (401, 403):
            raise PermissionError(f"Authentication failed (HTTP {response.status_code}). Check your API key.")
        if response.status_code == 429:
            raise RuntimeError("API rate limit exceeded (HTTP 429).")
        if response.status_code != 200:
            raise RuntimeError(f"ORS API error (HTTP {response.status_code}): {response.text}")

        return response.json()

    @staticmethod
    def calculate_bearing(coord1: List[float], coord2: List[float]) -> float:
        """Calculate the initial compass bearing in degrees (0-360°) from coord1 to coord2."""
        lon1, lat1 = math.radians(coord1[0]), math.radians(coord1[1])
        lon2, lat2 = math.radians(coord2[0]), math.radians(coord2[1])

        d_lon = lon2 - lon1
        x = math.sin(d_lon) * math.cos(lat2)
        y = math.cos(lat1) * math.sin(lat2) - (math.sin(lat1) * math.cos(lat2) * math.cos(d_lon))

        return round((math.degrees(math.atan2(x, y)) + 360) % 360, 2)

    @classmethod
    def calculate_co2_emission(
        cls,
        distance_km: float,
        vehicle_type: str = "passenger_car_default",
        custom_factor: Optional[float] = None
    ) -> float:
        """Estimate CO2 emissions in kilograms for a given distance and vehicle profile."""
        factor = custom_factor if custom_factor is not None else cls.EMISSION_FACTORS.get(
            vehicle_type, cls.EMISSION_FACTORS["passenger_car_default"]
        )
        return round(distance_km * factor, 3)

    def parse_routes(
        self,
        geojson_data: Dict[str, Any],
        origin_name: str = "Origin",
        destination_name: str = "Destination",
        vehicle_type: str = "passenger_car_default"
    ) -> List[Dict[str, Any]]:
        """Parse raw ORS GeoJSON into structured dictionaries containing metrics and geometry."""
        parsed_routes = []
        features = geojson_data.get("features", [])

        for idx, feature in enumerate(features):
            route_id = f"R{idx + 1}"
            props = feature.get("properties", {})
            summary = props.get("summary", {})
            segments = props.get("segments", [])
            coords = feature.get("geometry", {}).get("coordinates", [])

            distance_km = round(summary.get("distance", 0.0), 3)
            duration_sec = round(summary.get("duration", 0.0), 1)
            duration_min = round(duration_sec / 60.0, 2)
            initial_heading = self.calculate_bearing(coords[0], coords[1]) if len(coords) >= 2 else 0.0

            turn_steps = [
                {
                    "instruction": step.get("instruction", ""),
                    "distance_km": round(step.get("distance", 0.0), 3),
                    "duration_min": round(step.get("duration", 0.0) / 60.0, 2),
                    "name": step.get("name", ""),
                    "type": step.get("type", 0)
                }
                for seg in segments for step in seg.get("steps", [])
            ]

            parsed_routes.append({
                "route_id": route_id,
                "origin": origin_name,
                "destination": destination_name,
                "distance_km": distance_km,
                "duration_min": duration_min,
                "duration_sec": duration_sec,
                "estimated_co2_kg": self.calculate_co2_emission(distance_km, vehicle_type),
                "initial_heading_deg": initial_heading,
                "total_points": len(coords),
                "steps_count": len(turn_steps),
                "steps": turn_steps,
                "geometry_coords": coords,
                "data_source": "OpenRouteService (OpenStreetMap)",
                "vehicle_profile": vehicle_type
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
        share_factor: float = 0.6
    ) -> List[Dict[str, Any]]:
        """Fetch, parse, and return alternative routes between origin and destination."""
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

        return self.parse_routes(raw_geojson, origin_name, destination_name, vehicle_type)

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
        """Convert a list of parsed routes into a pandas DataFrame."""
        rows = [
            {
                "ID": r.get("route_id"),
                "Route ID": r.get("route_id"),
                "Scenario ID": scenario_id,
                "Test ID": test_id,
                "Origin": r.get("origin"),
                "Destination": r.get("destination"),
                "Distance (km)": r.get("distance_km"),
                "Duration (min)": r.get("duration_min"),
                "Estimated CO2 (kg)": r.get("estimated_co2_kg"),
                "Initial Heading (deg)": r.get("initial_heading_deg"),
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
    print("\nDrosophila-Inspired Sustainable Route Selection")
    client = OpenRouteServiceClient()

    start = input("Type source destination (e.g., Kadıköy, İstanbul): ").strip() or "Kadıköy, İstanbul"
    end = input("Type target destination (e.g., Beşiktaş, İstanbul): ").strip() or "Beşiktaş, İstanbul"

    try:
        routes = client.get_alternative_routes(start=start, end=end, target_alternatives=3)

        df = client.to_dataframe(routes, scenario_id="S1", test_id="T1")
        display_cols = ["ID", "Distance (km)", "Duration (min)", "Estimated CO2 (kg)", "Initial Heading (deg)"]
        print("\nCandidate Routes")
        print(df[display_cols].to_string(index=False))

        baselines = client.identify_baselines(routes)
        print("\nBaseline Methods")
        print(f"• Shortest Route:{baselines['shortest_route_id']}")
        print(f"• Fastest Route:{baselines['fastest_route_id']}")
        print(f"• Lowest CO2 Route):{baselines['lowest_co2_route_id']}\n")

    except Exception as err:
        print(f"\nError during route query: {err}")
