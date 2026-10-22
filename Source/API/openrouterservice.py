"""
OpenRouteService API Entegrasyon Modülü
Drosophila-Inspired Sustainable Route Selection Project

Bu modül, OpenRouteService (ORS) Directions ve Geocoding API'lerini kullanarak
karayolu rota alternatiflerini toplar, analiz eder ve Drosophila ilhamlı model ile
geleneksel yönlendirme yöntemlerinin (En Kısa Yol, En Hızlı Yol) karşılaştırılması
için gereken standartlaştırılmış rota özniteliklerini (mesafe, süre, CO2 emisyonu,
yönelim/heading açıları) hazırlar.

İlgili Proje Aşamaları:
- Aşama 3: Rota Verisi Hazırlığı (Standardized Route Dataset)
- Aşama 5: Temel Yöntem (Baseline) Uygulaması (Shortest Path, Fastest Path)
- Bölüm 8.3: Karayolu Rota Verileri
- Bölüm 8.4: CO2 Emisyon Tahminleri
"""

import os
import math
import json
import logging
from typing import List, Dict, Any, Optional, Tuple, Union
from pathlib import Path
import requests
import pandas as pd
from dotenv import load_dotenv, find_dotenv

# Loglama ayarları
logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger("OpenRouteService")

# Ortam değişkenlerini yükle (.env dosyasını otomatik ara)
dotenv_path = find_dotenv(usecwd=True)
if not dotenv_path:
    # Proje kök dizinindeki .env'yi dene
    possible_env = Path(__file__).resolve().parents[2] / ".env"
    if possible_env.exists():
        dotenv_path = str(possible_env)
load_dotenv(dotenv_path)


class OpenRouteServiceClient:
    """
    OpenRouteService REST API İstemcisi.
    
    Özellikler:
    - Adres / mekan isminden koordinat bulma (Geocoding)
    - Başlangıç ve hedef noktaları arasında alternatif karayolu rotaları çekme
    - Rota geometrisi üzerinden yönelim / heading (pusula açısı) hesaplama (Drosophila CX / E-PG modeli için)
    - Mesafe ve seyahat süresi özniteliklerini çıkarma
    - Rota bazlı tahmini CO2 emisyonu hesaplama
    - En Kısa Yol (Shortest) ve En Hızlı Yol (Fastest) temel yöntemlerini belirleme
    - Test senaryoları tablosu formatına uygun Pandas DataFrame veya JSON çıktısı üretme
    """

    BASE_URL = "https://api.openrouteservice.org"

    # Araç tiplerine göre standart CO2 emisyon faktörleri (kg CO2 / km)
    # Referans: Ortalama binek araç ~120g/km (0.120 kg/km)
    EMISSION_FACTORS = {
        "passenger_car_default": 0.120,   # Standart AB binek araç ortalaması
        "petrol_medium": 0.145,          # Benzinli binek araç
        "diesel_medium": 0.130,          # Dizel binek araç
        "hybrid": 0.085,                 # Hibrit binek araç
        "suv_heavy": 0.190,              # Ağır / SUV binek araç
        "electric_grid_avg": 0.050       # Elektrikli araç (şebeke emisyonu dahil)
    }

    def __init__(self, api_key: Optional[str] = None):
        """
        OpenRouteService istemcisini başlatır.
        
        API anahtarı öncelik sırası:
        1. Parametre olarak geçilen `api_key`
        2. .env dosyasındaki `openrouter_key`
        3. .env dosyasındaki `openrouteservice_key` veya `OPENROUTESERVICE_KEY`
        """
        self.api_key = (
            api_key
            or os.getenv("openrouter_key")
            or os.getenv("OPENROUTER_KEY")
            or os.getenv("openrouteservice_key")
            or os.getenv("OPENROUTESERVICE_KEY")
        )
        
        if not self.api_key or self.api_key.strip() == "":
            logger.warning(
                "OpenRouteService API anahtarı bulunamadı! "
                "Lütfen .env dosyasında 'openrouter_key' değişkenini tanımlayın."
            )

    @property
    def headers(self) -> Dict[str, str]:
        """API istekleri için yetkilendirme başlıklarını döner."""
        return {
            "Authorization": self.api_key or "",
            "Content-Type": "application/json; charset=utf-8",
            "Accept": "application/json, application/geo+json, application/gpx+xml, img/png; charset=utf-8"
        }

    def geocode(self, query: str, limit: int = 1) -> Optional[Tuple[float, float]]:
        """
        Metin olarak verilen adresi / yer adını [boylam, enlem] (lon, lat) koordinatına çevirir.
        
        Not: OpenRouteService standart olarak [longitude, latitude] sırasını kullanır.
        
        Args:
            query: Aranacak yer adı (Örn: 'Kadıköy, İstanbul')
            limit: Maksimum sonuç sayısı
            
        Returns:
            (longitude, latitude) tuple veya bulunamazsa None
        """
        if not self.api_key:
            raise ValueError("API anahtarı tanımlanmamış. .env dosyasında openrouter_key giriniz.")

        url = f"{self.BASE_URL}/geocode/search"
        params = {
            "api_key": self.api_key,
            "text": query,
            "size": limit
        }

        try:
            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()
            data = response.json()
            features = data.get("features", [])
            if features:
                coords = features[0]["geometry"]["coordinates"]
                logger.info(f"Geocoding başarılı: '{query}' -> lon={coords[0]}, lat={coords[1]}")
                return (float(coords[0]), float(coords[1]))
            else:
                logger.warning(f"Geocoding sonucu bulunamadı: '{query}'")
                return None
        except requests.RequestException as e:
            logger.error(f"Geocoding isteği başarısız: {e}")
            raise

    def get_directions_raw(
        self,
        coordinates: List[List[float]],
        profile: str = "driving-car",
        alternative_routes: Optional[Dict[str, Any]] = None,
        units: str = "km",
        language: str = "tr"
    ) -> Dict[str, Any]:
        """
        OpenRouteService Directions API'sine POST isteği gönderir ve ham GeoJSON yanıtını döner.
        
        Args:
            coordinates: [[start_lon, start_lat], [end_lon, end_lat]]
            profile: 'driving-car', 'driving-hgv', 'cycling-regular', 'foot-walking'
            alternative_routes: Alternatif rota ayarları, örn:
                                {"target_count": 3, "weight_factor": 1.4, "share_factor": 0.6}
            units: 'km' veya 'm'
            language: Adım talimatları dili ('tr', 'en')
            
        Returns:
            OpenRouteService GeoJSON yanıt sözlüğü
        """
        if not self.api_key:
            raise ValueError("API anahtarı tanımlanmamış. .env dosyasında openrouter_key giriniz.")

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

        try:
            response = requests.post(url, json=body, headers=self.headers, timeout=15)
            if response.status_code == 401 or response.status_code == 403:
                raise PermissionError(
                    f"OpenRouteService yetkilendirme hatası (HTTP {response.status_code}). "
                    "API anahtarınızın geçerli ve aktif olduğunu kontrol edin."
                )
            elif response.status_code == 429:
                raise RuntimeError("OpenRouteService API istek kotası aşıldı (HTTP 429).")
            elif response.status_code != 200:
                raise RuntimeError(
                    f"OpenRouteService API hatası (HTTP {response.status_code}): {response.text}"
                )

            return response.json()
        except requests.RequestException as e:
            logger.error(f"Directions API isteği başarısız: {e}")
            raise

    @staticmethod
    def calculate_bearing(coord1: List[float], coord2: List[float]) -> float:
        """
        İki coğrafi nokta arasındaki pusula açısını (azimut / bearing) hesaplar.
        
        Drosophila melanogaster'in Central Complex (CX) bölgesindeki E-PG pusula
        nöronları baş yönelimini (heading) 0-360 derece aralığında temsil eder.
        Bu fonksiyon rota başlangıç ve segment yönelimlerini hesaplar.
        
        Args:
            coord1: [lon1, lat1]
            coord2: [lon2, lat2]
            
        Returns:
            Pusula açısı (0° = Kuzey, 90° = Doğu, 180° = Güney, 270° = Batı)
        """
        lon1, lat1 = math.radians(coord1[0]), math.radians(coord1[1])
        lon2, lat2 = math.radians(coord2[0]), math.radians(coord2[1])

        d_lon = lon2 - lon1
        x = math.sin(d_lon) * math.cos(lat2)
        y = math.cos(lat1) * math.sin(lat2) - (math.sin(lat1) * math.cos(lat2) * math.cos(d_lon))

        initial_bearing = math.atan2(x, y)
        # Radyandan dereceye çevirip [0, 360) aralığına normalize et
        bearing_deg = (math.degrees(initial_bearing) + 360) % 360
        return round(bearing_deg, 2)

    @classmethod
    def calculate_co2_emission(
        cls,
        distance_km: float,
        vehicle_type: str = "passenger_car_default",
        custom_factor_kg_per_km: Optional[float] = None
    ) -> float:
        """
        Belirtilen mesafe için tahmini CO2 emisyonunu (kg CO2) hesaplar.
        
        Formül:
            CO2 (kg) = Mesafe (km) * Emisyon Faktörü (kg CO2 / km)
            
        Args:
            distance_km: Rota mesafesi (kilometre)
            vehicle_type: EMISSION_FACTORS anahtarlarından biri
            custom_factor_kg_per_km: Özel bir emisyon faktörü kullanılmak istenirse
            
        Returns:
            Tahmini CO2 emisyonu (kg CO2)
        """
        if custom_factor_kg_per_km is not None:
            factor = custom_factor_kg_per_km
        else:
            factor = cls.EMISSION_FACTORS.get(vehicle_type, cls.EMISSION_FACTORS["passenger_car_default"])

        return round(distance_km * factor, 3)

    def parse_routes(
        self,
        geojson_data: Dict[str, Any],
        origin_name: str = "Origin",
        destination_name: str = "Destination",
        vehicle_type: str = "passenger_car_default"
    ) -> List[Dict[str, Any]]:
        """
        OpenRouteService GeoJSON yanıtını ayrıştırarak proje gereksinimlerine
        uygun temiz ve yapılandırılmış rota alternatifleri listesi üretir.
        
        Args:
            geojson_data: get_directions_raw() çıktısı
            origin_name: Başlangıç noktası etiketi
            destination_name: Hedef noktası etiketi
            vehicle_type: CO2 emisyonu için araç tipi
            
        Returns:
            Yapılandırılmış rota sözlükleri listesi
        """
        parsed_routes: List[Dict[str, Any]] = []
        features = geojson_data.get("features", [])

        for idx, feature in enumerate(features):
            route_id = f"R{idx + 1}"
            properties = feature.get("properties", {})
            summary = properties.get("summary", {})
            segments = properties.get("segments", [])

            # Mesafe ve süre
            # ORS units='km' seçildiğinde distance km, duration saniye cinsindendir
            distance_km = round(summary.get("distance", 0.0), 3)
            duration_sec = round(summary.get("duration", 0.0), 1)
            duration_min = round(duration_sec / 60.0, 2)

            # Geometri
            geometry = feature.get("geometry", {})
            coords = geometry.get("coordinates", [])

            # Başlangıç yönelimi (Heading) açısı
            initial_heading = 0.0
            if len(coords) >= 2:
                initial_heading = self.calculate_bearing(coords[0], coords[1])

            # Dönüş adımları ve segment yönelimleri
            turn_steps = []
            if segments:
                for seg in segments:
                    for step in seg.get("steps", []):
                        turn_steps.append({
                            "instruction": step.get("instruction", ""),
                            "distance_km": round(step.get("distance", 0.0), 3),
                            "duration_min": round(step.get("duration", 0.0) / 60.0, 2),
                            "name": step.get("name", ""),
                            "type": step.get("type", 0)
                        })

            # Tahmini CO2 emisyonu
            co2_kg = self.calculate_co2_emission(distance_km, vehicle_type=vehicle_type)

            parsed_routes.append({
                "route_id": route_id,
                "origin": origin_name,
                "destination": destination_name,
                "distance_km": distance_km,
                "duration_min": duration_min,
                "duration_sec": duration_sec,
                "estimated_co2_kg": co2_kg,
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
        """
        Uçtan uca kullanım metodu: Başlangıç ve hedef noktalarını alır (adres metni veya koordinat),
        OpenRouteService'ten alternatif rotaları çeker, parse eder ve öznitelikleriyle birlikte döner.
        
        Args:
            start: Başlangıç adresi metni veya [lon, lat] koordinatı
            end: Hedef adresi metni veya [lon, lat] koordinatı
            target_alternatives: İstenen alternatif rota sayısı (2 veya 3)
            profile: Yönlendirme profili ('driving-car')
            vehicle_type: CO2 hesabı için araç profili
            weight_factor: Alternatif rotaların ana rotadan sapma çarpanı (1.2 - 1.6)
            share_factor: Alternatif rotaların ana rotayla ortak yol paylaşım oranı (0.4 - 0.7)
            
        Returns:
            Ayrıştırılmış ve standartlaştırılmış rota listesi
        """
        # 1. Başlangıç koordinatı çözümle
        if isinstance(start, str):
            origin_name = start
            start_coords = self.geocode(start)
            if not start_coords:
                raise ValueError(f"Başlangıç adresi koordinata çevrilemedi: {start}")
        else:
            start_coords = (float(start[0]), float(start[1]))
            origin_name = f"{start_coords[1]:.4f}, {start_coords[0]:.4f}"

        # 2. Hedef koordinatı çözümle
        if isinstance(end, str):
            destination_name = end
            end_coords = self.geocode(end)
            if not end_coords:
                raise ValueError(f"Hedef adresi koordinata çevrilemedi: {end}")
        else:
            end_coords = (float(end[0]), float(end[1]))
            destination_name = f"{end_coords[1]:.4f}, {end_coords[0]:.4f}"

        coordinates = [
            [start_coords[0], start_coords[1]],
            [end_coords[0], end_coords[1]]
        ]

        # 3. Alternatif rota ayarları
        alt_settings = {
            "target_count": target_alternatives,
            "weight_factor": weight_factor,
            "share_factor": share_factor
        }

        # 4. ORS API isteği
        logger.info(
            f"Rota sorgusu yapılıyor: {origin_name} -> {destination_name} "
            f"({target_alternatives} alternatif rota hedefleniyor)"
        )
        raw_geojson = self.get_directions_raw(
            coordinates=coordinates,
            profile=profile,
            alternative_routes=alt_settings,
            units="km"
        )

        # 5. Rota verilerini ayrıştır ve öznitelikleri hesapla
        parsed = self.parse_routes(
            geojson_data=raw_geojson,
            origin_name=origin_name,
            destination_name=destination_name,
            vehicle_type=vehicle_type
        )

        logger.info(f"{len(parsed)} adet alternatif rota başarıyla alındı ve işlendi.")
        return parsed

    @staticmethod
    def identify_baselines(routes: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Aday rotalar arasından geleneksel temel yöntemleri (Baselines) tespit eder
        ve proje dokümanında belirtilen yüzde farkı formülleriyle kıyaslar.
        
        Formüller (README Bölüm 9):
        - Distance Difference (%) = ((Seçilen - En Kısa) / En Kısa) * 100
        - Travel Time Difference (%) = ((Seçilen - En Hızlı) / En Hızlı) * 100
        - CO2 Difference (%) = ((Seçilen - Min CO2) / Min CO2) * 100
        """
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
    def to_dataframe(
        routes: List[Dict[str, Any]],
        scenario_id: str = "S1",
        test_id: str = "T1"
    ) -> pd.DataFrame:
        """
        Rota listesini 'Testler ve Senaryolar.xlsx' dosyasındaki şablona uygun
        bir Pandas DataFrame'e dönüştürür.
        """
        rows = []
        for r in routes:
            rows.append({
                "Senaryo ID": scenario_id,
                "Test ID": test_id,
                "Başlangıç Noktası": r.get("origin"),
                "Hedef Noktası": r.get("destination"),
                "Rota ID": r.get("route_id"),
                "Rota Mesafesi (km)": r.get("distance_km"),
                "Seyahat Süresi (dk)": r.get("duration_min"),
                "Tahmini CO₂ (kg)": r.get("estimated_co2_kg"),
                "Başlangıç Açısı (Heading °)": r.get("initial_heading_deg"),
                "Rota Kaynağı": r.get("data_source")
            })
        return pd.DataFrame(rows)

    @staticmethod
    def export_routes(
        routes: List[Dict[str, Any]],
        file_path: Union[str, Path],
        file_format: str = "json"
    ) -> None:
        """
        Rotaları JSON, Excel veya CSV dosyası olarak diske kaydeder.
        """
        path = Path(file_path)
        path.parent.mkdir(parents=True, exist_ok=True)

        if file_format.lower() == "json":
            with open(path, "w", encoding="utf-8") as f:
                json.dump(routes, f, ensure_ascii=False, indent=2)
            logger.info(f"Rotalar JSON olarak kaydedildi: {path}")
        elif file_format.lower() in ["excel", "xlsx"]:
            df = OpenRouteServiceClient.to_dataframe(routes)
            df.to_excel(path, index=False)
            logger.info(f"Rotalar Excel olarak kaydedildi: {path}")
        elif file_format.lower() == "csv":
            df = OpenRouteServiceClient.to_dataframe(routes)
            df.to_csv(path, index=False, encoding="utf-8-sig")
            logger.info(f"Rotalar CSV olarak kaydedildi: {path}")
        else:
            raise ValueError(f"Desteklenmeyen dosya formatı: {file_format}")


# Kolay erişim için takma ad (alias)
OpenRouteService = OpenRouteServiceClient


# =====================================================================
# MODÜL TEST VE ÖRNEK KULLANIM
# =====================================================================
if __name__ == "__main__":
    print("=" * 70)
    print("Drosophila-Inspired Sustainable Route Selection")
    print("OpenRouteService API Entegrasyon Modülü")
    print("=" * 70)

    client = OpenRouteServiceClient()

    if not client.api_key:
        print("\n[UYARI] openrouter_key henüz .env dosyasına eklenmemiş veya boş.")
        print("Lütfen 'Drosophila-Inspired-Sustainable-Route-Selection/.env' dosyasını açıp:")
        print('openrouter_key="SENIN_API_KEYIN"')
        print("şeklinde tanımlayın. Ardından bu scripti tekrar çalıştırabilirsiniz.\n")
    else:
        print(f"\n[BİLGİ] API anahtarı yüklendi (uzunluk: {len(client.api_key)} karakter).")
        print("[TEST] Örnek rota sorgulanıyor: Kadıköy -> Beşiktaş, İstanbul...")

        try:
            # Örnek test rotası: Kadıköy Rıhtım -> Beşiktaş Meydan
            routes = client.get_alternative_routes(
                start="Kadıköy, İstanbul",
                end="Beşiktaş, İstanbul",
                target_alternatives=3
            )

            print(f"\n[BAŞARILI] {len(routes)} adet rota alternatifi bulundu:\n")
            df = client.to_dataframe(routes, scenario_id="S1", test_id="T1")
            print(df[["Rota ID", "Rota Mesafesi (km)", "Seyahat Süresi (dk)", "Tahmini CO₂ (kg)", "Başlangıç Açısı (Heading °)"]].to_string(index=False))

            # Temel Yöntemler (Baselines) Analizi
            baselines = client.identify_baselines(routes)
            print("\n[TEMEL YÖNTEMLER - BASELINES]")
            print(f"• En Kısa Rota (Shortest Path): {baselines['shortest_route_id']}")
            print(f"• En Hızlı Rota (Fastest Path):  {baselines['fastest_route_id']}")
            print(f"• En Düşük CO2 (Min CO2):       {baselines['lowest_co2_route_id']}")

            print("\n[ÖDÜNLEŞİM ANALİZİ (TRADEOFFS)]")
            for t in baselines["tradeoff_analysis"]:
                print(
                    f"• {t['route_id']}: Mesafe={t['distance_km']} km (Fark: {t['distance_diff_pct']:+.1f}%), "
                    f"Süre={t['duration_min']} dk (Fark: {t['travel_time_diff_pct']:+.1f}%), "
                    f"CO2={t['estimated_co2_kg']} kg (Fark: {t['co2_diff_pct']:+.1f}%)"
                )

        except Exception as err:
            print(f"\n[HATA] Rota sorgusu sırasında hata oluştu: {err}")
