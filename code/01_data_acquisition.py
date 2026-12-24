"""
01_data_acquisition.py
BDS2203 - Data Processing Course Project
Weather Data Processing Project

Collects real-world data from 4 distinct sources:
  1. Open-Meteo Historical Weather Archive REST API (daily weather for 12 cities, full year 2025)
  2. Open-Meteo Air Quality REST API (hourly air quality aggregated to daily for 12 cities, full year 2025)
  3. REST Countries API + Curated City Metadata CSV (geographic, demographic, climate zone attributes)
  4. WMO Weather Interpretation Codes & EPA AQI Thresholds JSON reference files
"""

import json
import os
import time
from datetime import datetime
import urllib.request
import urllib.parse
import pandas as pd

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW_DIR = os.path.join(BASE_DIR, "data", "raw")
os.makedirs(RAW_DIR, exist_ok=True)

START_DATE = "2025-01-01"
END_DATE = "2025-12-31"

# 12 cities: 8 Bangladesh divisional headquarters + 4 regional/global benchmark cities
CITIES = [
    {"city_id": "BD-DAC", "city_name": "Dhaka", "country_code": "BD", "division_or_state": "Dhaka", "latitude": 23.8103, "longitude": 90.4125, "elevation_m": 4, "population": 10278882, "climate_zone": "Tropical Savanna (Aw)", "is_coastal": False, "is_bangladesh": True},
    {"city_id": "BD-CGP", "city_name": "Chattogram", "country_code": "BD", "division_or_state": "Chattogram", "latitude": 22.3569, "longitude": 91.7832, "elevation_m": 6, "population": 3227246, "climate_zone": "Tropical Monsoon (Am)", "is_coastal": True, "is_bangladesh": True},
    {"city_id": "BD-ZYL", "city_name": "Sylhet", "country_code": "BD", "division_or_state": "Sylhet", "latitude": 24.8949, "longitude": 91.8687, "elevation_m": 35, "population": 532426, "climate_zone": "Humid Subtropical (Cwa)", "is_coastal": False, "is_bangladesh": True},
    {"city_id": "BD-RJH", "city_name": "Rajshahi", "country_code": "BD", "division_or_state": "Rajshahi", "latitude": 24.3745, "longitude": 88.6042, "elevation_m": 18, "population": 552791, "climate_zone": "Tropical Savanna (Aw)", "is_coastal": False, "is_bangladesh": True},
    {"city_id": "BD-KHL", "city_name": "Khulna", "country_code": "BD", "division_or_state": "Khulna", "latitude": 22.8456, "longitude": 89.5403, "elevation_m": 9, "population": 718735, "climate_zone": "Tropical Savanna (Aw)", "is_coastal": True, "is_bangladesh": True},
    {"city_id": "BD-BZL", "city_name": "Barishal", "country_code": "BD", "division_or_state": "Barishal", "latitude": 22.7010, "longitude": 90.3535, "elevation_m": 2, "population": 419351, "climate_zone": "Tropical Monsoon (Am)", "is_coastal": True, "is_bangladesh": True},
    {"city_id": "BD-RGP", "city_name": "Rangpur", "country_code": "BD", "division_or_state": "Rangpur", "latitude": 25.7439, "longitude": 89.2752, "elevation_m": 34, "population": 708384, "climate_zone": "Humid Subtropical (Cwa)", "is_coastal": False, "is_bangladesh": True},
    {"city_id": "BD-MYM", "city_name": "Mymensingh", "country_code": "BD", "division_or_state": "Mymensingh", "latitude": 24.7471, "longitude": 90.4203, "elevation_m": 19, "population": 576722, "climate_zone": "Humid Subtropical (Cwa)", "is_coastal": False, "is_bangladesh": True},
    {"city_id": "IN-CCU", "city_name": "Kolkata", "country_code": "IN", "division_or_state": "West Bengal", "latitude": 22.5726, "longitude": 88.3639, "elevation_m": 9, "population": 14850000, "climate_zone": "Tropical Savanna (Aw)", "is_coastal": True, "is_bangladesh": False},
    {"city_id": "IN-DEL", "city_name": "Delhi", "country_code": "IN", "division_or_state": "NCT Delhi", "latitude": 28.6139, "longitude": 77.2090, "elevation_m": 216, "population": 32941000, "climate_zone": "Hot Semi-Arid (BSh)", "is_coastal": False, "is_bangladesh": False},
    {"city_id": "SG-SIN", "city_name": "Singapore", "country_code": "SG", "division_or_state": "Central Region", "latitude": 1.3521, "longitude": 103.8198, "elevation_m": 15, "population": 5917600, "climate_zone": "Tropical Rainforest (Af)", "is_coastal": True, "is_bangladesh": False},
    {"city_id": "JP-TYO", "city_name": "Tokyo", "country_code": "JP", "division_or_state": "Kanto", "latitude": 35.6762, "longitude": 139.6503, "elevation_m": 40, "population": 37115000, "climate_zone": "Humid Subtropical (Cfa)", "is_coastal": True, "is_bangladesh": False},
]

WMO_WEATHER_CODES = [
    {"weather_code": 0, "weather_description": "Clear sky", "weather_category": "Clear", "severity_level": 1},
    {"weather_code": 1, "weather_description": "Mainly clear", "weather_category": "Clear", "severity_level": 1},
    {"weather_code": 2, "weather_description": "Partly cloudy", "weather_category": "Cloudy", "severity_level": 1},
    {"weather_code": 3, "weather_description": "Overcast", "weather_category": "Cloudy", "severity_level": 2},
    {"weather_code": 45, "weather_description": "Fog", "weather_category": "Fog", "severity_level": 2},
    {"weather_code": 48, "weather_description": "Depositing rime fog", "weather_category": "Fog", "severity_level": 3},
    {"weather_code": 51, "weather_description": "Light drizzle", "weather_category": "Drizzle", "severity_level": 2},
    {"weather_code": 53, "weather_description": "Moderate drizzle", "weather_category": "Drizzle", "severity_level": 2},
    {"weather_code": 55, "weather_description": "Dense drizzle", "weather_category": "Drizzle", "severity_level": 3},
    {"weather_code": 61, "weather_description": "Slight rain", "weather_category": "Rain", "severity_level": 2},
    {"weather_code": 63, "weather_description": "Moderate rain", "weather_category": "Rain", "severity_level": 3},
    {"weather_code": 65, "weather_description": "Heavy rain", "weather_category": "Rain", "severity_level": 4},
    {"weather_code": 71, "weather_description": "Slight snowfall", "weather_category": "Snow", "severity_level": 3},
    {"weather_code": 73, "weather_description": "Moderate snowfall", "weather_category": "Snow", "severity_level": 4},
    {"weather_code": 75, "weather_description": "Heavy snowfall", "weather_category": "Snow", "severity_level": 5},
    {"weather_code": 80, "weather_description": "Slight rain showers", "weather_category": "Rain", "severity_level": 2},
    {"weather_code": 81, "weather_description": "Moderate rain showers", "weather_category": "Rain", "severity_level": 3},
    {"weather_code": 82, "weather_description": "Violent rain showers", "weather_category": "Rain", "severity_level": 5},
    {"weather_code": 95, "weather_description": "Thunderstorm", "weather_category": "Thunderstorm", "severity_level": 5},
    {"weather_code": 96, "weather_description": "Thunderstorm with slight hail", "weather_category": "Thunderstorm", "severity_level": 5},
    {"weather_code": 99, "weather_description": "Thunderstorm with heavy hail", "weather_category": "Thunderstorm", "severity_level": 5},
]


def fetch_json(url: str, retries: int = 3, delay: float = 2.0):
    req = urllib.request.Request(url, headers={"User-Agent": "BDS2203-Weather-Data-Pipeline/1.0"})
    for attempt in range(1, retries + 1):
        try:
            with urllib.request.urlopen(req, timeout=45) as resp:
                return json.loads(resp.read().decode("utf-8"))
        except Exception as exc:
            print(f"  [Attempt {attempt}/{retries}] Error fetching {url[:80]}...: {exc}")
            if attempt < retries:
                time.sleep(delay * attempt)
            else:
                raise


def fetch_countries_metadata():
    print("[Source 3] Fetching country metadata from World Bank REST API...")
    url = "https://api.worldbank.org/v2/country/BD;IN;SG;JP?format=json"
    data = fetch_json(url)
    if not isinstance(data, list) or len(data) < 2 or not isinstance(data[1], list):
        raise RuntimeError(f"Unexpected World Bank API response: {data}")
    country_map = {}
    for item in data[1]:
        code = item.get("iso2Code")
        country_map[code] = {
            "country_name": item.get("name", code),
            "continent_region": item.get("region", {}).get("value", ""),
            "income_level": item.get("incomeLevel", {}).get("value", ""),
            "capital_city": item.get("capitalCity", ""),
        }
    rows = []
    for c in CITIES:
        cm = country_map.get(c["country_code"], {})
        row = {**c, **cm}
        rows.append(row)

    df_cities = pd.DataFrame(rows)
    csv_path = os.path.join(RAW_DIR, "cities_metadata.csv")
    df_cities.to_csv(csv_path, index=False)
    print(f"  Saved {len(df_cities)} cities to {csv_path}")
    return df_cities


def fetch_weather_archive():
    print(f"[Source 1] Fetching 2025 daily weather from Open-Meteo Archive REST API ({START_DATE} to {END_DATE})...")
    all_records = []
    daily_vars = ",".join([
        "weather_code",
        "temperature_2m_max",
        "temperature_2m_min",
        "temperature_2m_mean",
        "apparent_temperature_mean",
        "precipitation_sum",
        "rain_sum",
        "wind_speed_10m_max",
        "relative_humidity_2m_mean",
        "shortwave_radiation_sum",
    ])
    for c in CITIES:
        params = urllib.parse.urlencode({
            "latitude": c["latitude"],
            "longitude": c["longitude"],
            "start_date": START_DATE,
            "end_date": END_DATE,
            "daily": daily_vars,
            "timezone": "auto",
        })
        url = f"https://archive-api.open-meteo.com/v1/archive?{params}"
        payload = fetch_json(url)
        daily = payload.get("daily", {})
        dates = daily.get("time", [])
        for i, d in enumerate(dates):
            all_records.append({
                "city_id": c["city_id"],
                "city_name": c["city_name"],
                "date": d,
                "weather_code": daily["weather_code"][i],
                "temperature_2m_max": daily["temperature_2m_max"][i],
                "temperature_2m_min": daily["temperature_2m_min"][i],
                "temperature_2m_mean": daily["temperature_2m_mean"][i],
                "apparent_temperature_mean": daily["apparent_temperature_mean"][i],
                "precipitation_sum": daily["precipitation_sum"][i],
                "rain_sum": daily["rain_sum"][i],
                "wind_speed_10m_max": daily["wind_speed_10m_max"][i],
                "relative_humidity_2m_mean": daily["relative_humidity_2m_mean"][i],
                "shortwave_radiation_sum": daily["shortwave_radiation_sum"][i],
                "api_timezone": payload.get("timezone", ""),
            })
        print(f"  Fetched {len(dates)} weather days for {c['city_name']}")
        time.sleep(0.3)

    json_path = os.path.join(RAW_DIR, "raw_weather_2025.json")
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(all_records, f, indent=2)
    df = pd.DataFrame(all_records)
    csv_path = os.path.join(RAW_DIR, "raw_weather_2025.csv")
    df.to_csv(csv_path, index=False)
    print(f"  Saved {len(all_records)} total weather records to {json_path} and {csv_path}")
    return df


def fetch_air_quality():
    print(f"[Source 2] Fetching 2025 air quality from Open-Meteo Air Quality REST API ({START_DATE} to {END_DATE})...")
    hourly_vars = "pm2_5,pm10,carbon_monoxide,nitrogen_dioxide,ozone,us_aqi"
    all_daily_records = []

    for c in CITIES:
        params = urllib.parse.urlencode({
            "latitude": c["latitude"],
            "longitude": c["longitude"],
            "start_date": START_DATE,
            "end_date": END_DATE,
            "hourly": hourly_vars,
            "timezone": "auto",
        })
        url = f"https://air-quality-api.open-meteo.com/v1/air-quality?{params}"
        payload = fetch_json(url)
        hourly = payload.get("hourly", {})
        times = hourly.get("time", [])
        df_h = pd.DataFrame({
            "datetime": times,
            "pm2_5": hourly.get("pm2_5", []),
            "pm10": hourly.get("pm10", []),
            "carbon_monoxide": hourly.get("carbon_monoxide", []),
            "nitrogen_dioxide": hourly.get("nitrogen_dioxide", []),
            "ozone": hourly.get("ozone", []),
            "us_aqi": hourly.get("us_aqi", []),
        })
        df_h["date"] = df_h["datetime"].str.slice(0, 10)
        df_d = df_h.groupby("date", as_index=False).agg(
            pm2_5_mean=("pm2_5", "mean"),
            pm2_5_max=("pm2_5", "max"),
            pm10_mean=("pm10", "mean"),
            carbon_monoxide_mean=("carbon_monoxide", "mean"),
            nitrogen_dioxide_mean=("nitrogen_dioxide", "mean"),
            ozone_mean=("ozone", "mean"),
            us_aqi_mean=("us_aqi", "mean"),
            us_aqi_max=("us_aqi", "max"),
            hourly_obs_count=("pm2_5", "count"),
        )
        df_d["city_id"] = c["city_id"]
        df_d["city_name"] = c["city_name"]
        for col in ["pm2_5_mean", "pm2_5_max", "pm10_mean", "carbon_monoxide_mean", "nitrogen_dioxide_mean", "ozone_mean", "us_aqi_mean", "us_aqi_max"]:
            df_d[col] = df_d[col].round(2)
        all_daily_records.extend(df_d.to_dict(orient="records"))
        print(f"  Fetched & aggregated {len(df_d)} AQ days for {c['city_name']}")
        time.sleep(0.3)

    json_path = os.path.join(RAW_DIR, "raw_air_quality_2025.json")
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(all_daily_records, f, indent=2)
    df = pd.DataFrame(all_daily_records)
    csv_path = os.path.join(RAW_DIR, "raw_air_quality_2025.csv")
    df.to_csv(csv_path, index=False)
    print(f"  Saved {len(all_daily_records)} total air quality records to {json_path} and {csv_path}")
    return df


def save_reference_json():
    print("[Source 4] Writing WMO weather codes JSON reference file...")
    path = os.path.join(RAW_DIR, "wmo_weather_codes.json")
    with open(path, "w", encoding="utf-8") as f:
        json.dump(WMO_WEATHER_CODES, f, indent=2)
    print(f"  Saved {len(WMO_WEATHER_CODES)} WMO weather codes to {path}")


if __name__ == "__main__":
    started = datetime.now().isoformat()
    print(f"=== Weather Data Acquisition Started ({started}) ===")
    save_reference_json()
    fetch_countries_metadata()
    fetch_weather_archive()
    fetch_air_quality()
    print("=== Data Acquisition Complete ===")
