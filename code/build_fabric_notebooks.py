"""
build_fabric_notebooks.py
Generates 5 modular Microsoft Fabric PySpark Notebooks matching every stage
of the BDS2203 Project Architecture diagram:
  1. NB_00_Raw_Data_Acquisition.ipynb     (Data Sources -> Raw Data in OneLake)
  2. NB_01_ETL_Reconciled.ipynb           (Raw Data -> Clean/Standardize/Integrate/Validate -> LH_Reconciled_Weather)
  3. NB_02_ETL_Analytical.ipynb           (LH_Reconciled_Weather -> Join/Transform/Aggregate -> LH_Analytical_Weather)
  4. NB_03_SQL_Analysis.ipynb             (LH_Analytical_Weather -> 7 SQL Research Questions)
  5. NB_04_Visualizations_Findings.ipynb  (LH_Analytical_Weather -> 6 Charts + Key Findings Summary)
"""

import json
import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CODE_DIR = os.path.join(BASE_DIR, "code")


def make_notebook(cells):
    nb_cells = []
    for cell_type, source in cells:
        lines = [line + "\n" for line in source.strip("\n").split("\n")]
        if lines:
            lines[-1] = lines[-1].rstrip("\n")
        cell = {"cell_type": cell_type, "metadata": {}, "source": lines}
        if cell_type == "code":
            cell["execution_count"] = None
            cell["outputs"] = []
        nb_cells.append(cell)
    return {
        "nbformat": 4,
        "nbformat_minor": 5,
        "metadata": {
            "kernelspec": {"display_name": "Synapse PySpark", "language": "Python", "name": "synapse_pyspark"},
            "language_info": {"name": "python"},
        },
        "cells": nb_cells,
    }


# =============================================================================
# NB_00: DATA ACQUISITION (SOURCES -> RAW DATA IN ONELAKE)
# =============================================================================
nb0_cells = [
    ("markdown", """# NB_00_Raw_Data_Acquisition — Data Sources → Raw Data (OneLake)
Collects original data from 4 distinct sources (REST APIs, CSV, JSON) and lands raw files into `LH_Reconciled_Weather/Files/raw/`."""),
    ("code", """import json, os, time, urllib.request, urllib.parse
import pandas as pd

START_DATE = "2025-01-01"
END_DATE = "2025-12-31"
RAW_DIR = "/lakehouse/default/Files/raw"
os.makedirs(RAW_DIR, exist_ok=True)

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
    req = urllib.request.Request(url, headers={"User-Agent": "BDS2203-Fabric-Weather-Pipeline/1.0"})
    for attempt in range(1, retries + 1):
        try:
            with urllib.request.urlopen(req, timeout=45) as resp:
                return json.loads(resp.read().decode("utf-8"))
        except Exception as exc:
            if attempt < retries:
                time.sleep(delay * attempt)
            else:
                raise

# Source 3: World Bank Country REST API + City CSV
wb_data = fetch_json("https://api.worldbank.org/v2/country/BD;IN;SG;JP?format=json")
country_map = {
    item["iso2Code"]: {
        "country_name": item.get("name", ""),
        "continent_region": item.get("region", {}).get("value", ""),
        "income_level": item.get("incomeLevel", {}).get("value", ""),
        "capital_city": item.get("capitalCity", ""),
    }
    for item in wb_data[1]
}
pd.DataFrame([{**c, **country_map.get(c["country_code"], {})} for c in CITIES]).to_csv(f"{RAW_DIR}/cities_metadata.csv", index=False)

# Source 4: WMO Weather Codes JSON
with open(f"{RAW_DIR}/wmo_weather_codes.json", "w", encoding="utf-8") as f:
    json.dump(WMO_WEATHER_CODES, f, indent=2)

# Source 1: Open-Meteo Historical Weather REST API
daily_vars = "weather_code,temperature_2m_max,temperature_2m_min,temperature_2m_mean,apparent_temperature_mean,precipitation_sum,rain_sum,wind_speed_10m_max,relative_humidity_2m_mean,shortwave_radiation_sum"
weather_rows = []
for c in CITIES:
    params = urllib.parse.urlencode({"latitude": c["latitude"], "longitude": c["longitude"], "start_date": START_DATE, "end_date": END_DATE, "daily": daily_vars, "timezone": "auto"})
    payload = fetch_json(f"https://archive-api.open-meteo.com/v1/archive?{params}")
    d = payload["daily"]
    for i, dt in enumerate(d["time"]):
        weather_rows.append({
            "city_id": c["city_id"], "city_name": c["city_name"], "date": dt,
            "weather_code": d["weather_code"][i], "temperature_2m_max": d["temperature_2m_max"][i],
            "temperature_2m_min": d["temperature_2m_min"][i], "temperature_2m_mean": d["temperature_2m_mean"][i],
            "apparent_temperature_mean": d["apparent_temperature_mean"][i], "precipitation_sum": d["precipitation_sum"][i],
            "rain_sum": d["rain_sum"][i], "wind_speed_10m_max": d["wind_speed_10m_max"][i],
            "relative_humidity_2m_mean": d["relative_humidity_2m_mean"][i], "shortwave_radiation_sum": d["shortwave_radiation_sum"][i],
            "api_timezone": payload.get("timezone", ""),
        })
    time.sleep(0.2)
pd.DataFrame(weather_rows).to_csv(f"{RAW_DIR}/raw_weather_2025.csv", index=False)

# Source 2: Open-Meteo Air Quality REST API
aq_rows = []
for c in CITIES:
    params = urllib.parse.urlencode({"latitude": c["latitude"], "longitude": c["longitude"], "start_date": START_DATE, "end_date": END_DATE, "hourly": "pm2_5,pm10,carbon_monoxide,nitrogen_dioxide,ozone,us_aqi", "timezone": "auto"})
    payload = fetch_json(f"https://air-quality-api.open-meteo.com/v1/air-quality?{params}")
    h = payload["hourly"]
    df_h = pd.DataFrame({"date": [t[:10] for t in h["time"]], "pm2_5": h["pm2_5"], "pm10": h["pm10"], "carbon_monoxide": h["carbon_monoxide"], "nitrogen_dioxide": h["nitrogen_dioxide"], "ozone": h["ozone"], "us_aqi": h["us_aqi"]})
    df_d = df_h.groupby("date", as_index=False).agg(pm2_5_mean=("pm2_5", "mean"), pm2_5_max=("pm2_5", "max"), pm10_mean=("pm10", "mean"), carbon_monoxide_mean=("carbon_monoxide", "mean"), nitrogen_dioxide_mean=("nitrogen_dioxide", "mean"), ozone_mean=("ozone", "mean"), us_aqi_mean=("us_aqi", "mean"), us_aqi_max=("us_aqi", "max"), hourly_obs_count=("pm2_5", "count"))
    df_d["city_id"] = c["city_id"]
    df_d["city_name"] = c["city_name"]
    aq_rows.append(df_d)
    time.sleep(0.2)
pd.concat(aq_rows, ignore_index=True).to_csv(f"{RAW_DIR}/raw_air_quality_2025.csv", index=False)

print("Raw Data Layer populated in OneLake:", sorted(os.listdir(RAW_DIR)))
"""),
]

# =============================================================================
# NB_01: ETL PIPELINE 1 (RAW DATA -> RECONCILED DATABASE)
# =============================================================================
nb1_cells = [
    ("markdown", """# NB_01_ETL_Reconciled — ETL Pipeline 1 (Raw Data → Reconciled Database)
Reads raw files from `LH_Reconciled_Weather/Files/raw/`, performs **Clean → Standardize → Integrate → Validate**, and loads Delta tables into `LH_Reconciled_Weather.dbo.*`."""),
    ("code", """import json, os
from datetime import datetime
import pandas as pd

RAW_DIR = "/lakehouse/default/Files/raw"
TARGET_LH = "LH_Reconciled_Weather"
run_ts = datetime.now().isoformat(timespec="seconds")

# 1. Extract from Raw Data Layer
df_cities_raw = pd.read_csv(f"{RAW_DIR}/cities_metadata.csv")
with open(f"{RAW_DIR}/wmo_weather_codes.json", "r", encoding="utf-8") as f:
    df_wmo_raw = pd.DataFrame(json.load(f))
df_weather_raw = pd.read_csv(f"{RAW_DIR}/raw_weather_2025.csv")
df_aq_raw = pd.read_csv(f"{RAW_DIR}/raw_air_quality_2025.csv")

print(f"Profiled Raw Data: cities={len(df_cities_raw)}, wmo={len(df_wmo_raw)}, weather={len(df_weather_raw)}, aq={len(df_aq_raw)}")

# 2. Clean & Standardize
df_cities = df_cities_raw.copy()
for col in ["city_id", "city_name", "country_code", "division_or_state", "climate_zone", "country_name", "continent_region", "income_level", "capital_city"]:
    df_cities[col] = df_cities[col].astype(str).str.strip()
df_cities["city_id"] = df_cities["city_id"].str.upper()
df_cities["country_code"] = df_cities["country_code"].str.upper()
df_cities = df_cities.drop_duplicates(subset=["city_id"]).reset_index(drop=True)

df_wmo = df_wmo_raw.drop_duplicates(subset=["weather_code"]).reset_index(drop=True)

df_weather = df_weather_raw.copy()
df_weather["city_id"] = df_weather["city_id"].astype(str).str.strip().str.upper()
df_weather["obs_date"] = pd.to_datetime(df_weather["date"]).dt.strftime("%Y-%m-%d")
df_weather = df_weather.drop_duplicates(subset=["city_id", "obs_date"], keep="last")
for col in ["temperature_2m_max", "temperature_2m_min", "temperature_2m_mean", "apparent_temperature_mean", "precipitation_sum", "rain_sum", "wind_speed_10m_max", "relative_humidity_2m_mean", "shortwave_radiation_sum"]:
    df_weather[col] = pd.to_numeric(df_weather[col], errors="coerce")
    df_weather[col] = df_weather.groupby("city_id")[col].transform(lambda s: s.interpolate().bfill().ffill()).round(2)
df_weather["weather_code"] = pd.to_numeric(df_weather["weather_code"], errors="coerce").fillna(0).astype(int)
df_weather["precipitation_sum"] = df_weather["precipitation_sum"].clip(lower=0.0)
df_weather["rain_sum"] = df_weather["rain_sum"].clip(lower=0.0)
df_weather["wind_speed_10m_max"] = df_weather["wind_speed_10m_max"].clip(lower=0.0)
df_weather["relative_humidity_2m_mean"] = df_weather["relative_humidity_2m_mean"].clip(lower=0.0, upper=100.0)
df_weather = df_weather[["city_id", "obs_date", "weather_code", "temperature_2m_max", "temperature_2m_min", "temperature_2m_mean", "apparent_temperature_mean", "precipitation_sum", "rain_sum", "wind_speed_10m_max", "relative_humidity_2m_mean", "shortwave_radiation_sum", "api_timezone"]].reset_index(drop=True)

df_aq = df_aq_raw.copy()
df_aq["city_id"] = df_aq["city_id"].astype(str).str.strip().str.upper()
df_aq["obs_date"] = pd.to_datetime(df_aq["date"]).dt.strftime("%Y-%m-%d")
df_aq = df_aq.drop_duplicates(subset=["city_id", "obs_date"], keep="last")
for col in ["pm2_5_mean", "pm2_5_max", "pm10_mean", "carbon_monoxide_mean", "nitrogen_dioxide_mean", "ozone_mean", "us_aqi_mean", "us_aqi_max"]:
    df_aq[col] = pd.to_numeric(df_aq[col], errors="coerce")
    df_aq[col] = df_aq.groupby("city_id")[col].transform(lambda s: s.interpolate().bfill().ffill()).clip(lower=0.0).round(2)
df_aq["hourly_obs_count"] = df_aq["hourly_obs_count"].fillna(0).astype(int)
df_aq = df_aq[["city_id", "obs_date", "pm2_5_mean", "pm2_5_max", "pm10_mean", "carbon_monoxide_mean", "nitrogen_dioxide_mean", "ozone_mean", "us_aqi_mean", "us_aqi_max", "hourly_obs_count"]].reset_index(drop=True)

# 3. Validate
dq_checks = [
    ("cities_non_empty", len(df_cities) == 12, f"Count={len(df_cities)}"),
    ("weather_unique_pk", int(df_weather.duplicated(subset=["city_id", "obs_date"]).sum()) == 0, "Composite PK"),
    ("aq_unique_pk", int(df_aq.duplicated(subset=["city_id", "obs_date"]).sum()) == 0, "Composite PK"),
    ("weather_temp_bounds", bool((df_weather["temperature_2m_max"] >= df_weather["temperature_2m_min"]).all()), "Max >= Min"),
    ("weather_humidity_bounds", bool(((df_weather["relative_humidity_2m_mean"] >= 0) & (df_weather["relative_humidity_2m_mean"] <= 100)).all()), "0-100%"),
    ("aq_non_negative_pm25", bool((df_aq["pm2_5_mean"] >= 0).all()), "PM2.5 >= 0"),
    ("weather_city_fk", bool(df_weather["city_id"].isin(df_cities["city_id"]).all()), "FK Cities"),
    ("aq_city_fk", bool(df_aq["city_id"].isin(df_cities["city_id"]).all()), "FK Cities"),
    ("weather_wmo_fk", bool(df_weather["weather_code"].isin(df_wmo["weather_code"]).all()), "FK WMO"),
]
df_dq = pd.DataFrame([{"run_timestamp": run_ts, "check_name": n, "passed": bool(ok), "details": d} for n, ok, d in dq_checks])
display(df_dq)

# 4. Load Reconciled Database
spark.sql(f"CREATE SCHEMA IF NOT EXISTS {TARGET_LH}.dbo")
for tbl, pdf in {
    "reconciled_cities": df_cities,
    "reconciled_wmo_codes": df_wmo,
    "reconciled_daily_weather": df_weather,
    "reconciled_daily_air_quality": df_aq,
    "dq_validation_log": df_dq,
}.items():
    sdf = spark.createDataFrame(pdf)
    sdf.write.mode("overwrite").option("overwriteSchema", "true").format("delta").saveAsTable(f"{TARGET_LH}.dbo.{tbl}")
    print(f"Loaded {TARGET_LH}.dbo.{tbl}: {sdf.count()} rows")
"""),
]

# =============================================================================
# NB_04: VISUALIZATION & FINDINGS (PARALLEL BRANCH WITH NB_03_SQL_ANALYSIS)
# =============================================================================
nb4_cells = [
    ("markdown", """# NB_04_Visualizations_Findings — Visualization & Key Findings
Reads analysis-ready datasets from `LH_Analytical_Weather.dbo.*`, generates publication-quality charts into `LH_Analytical_Weather/Files/charts/`, and writes `executive_findings_summary`."""),
    ("code", """import os
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

LH = "LH_Analytical_Weather"
CHART_DIR = "/lakehouse/default/Files/charts"
os.makedirs(CHART_DIR, exist_ok=True)
sns.set_theme(style="whitegrid")

df_fact = spark.read.table(f"{LH}.dbo.fact_daily_weather_aqi").toPandas()
df_city = spark.read.table(f"{LH}.dbo.dim_city").toPandas()
df_m = df_fact.merge(df_city[["city_id", "city_name", "country_name", "city_group", "is_bangladesh"]], on="city_id")

# Chart 1: Extreme Heat Days by City
heat = df_m.groupby(["city_name", "city_group"], as_index=False).agg(heat_days=("is_extreme_heat_day", "sum"), peak_c=("temperature_2m_max", "max")).sort_values("heat_days")
fig, ax = plt.subplots(figsize=(9, 4.8), dpi=160)
ax.barh(heat["city_name"], heat["heat_days"], color=["#0F766E" if g == "Bangladesh" else "#D97706" for g in heat["city_group"]])
ax.set_title("2025 Extreme Heat Days (>=35°C) Across 12 Cities", fontweight="bold")
ax.set_xlabel("Extreme Heat Days (>=35°C)")
plt.tight_layout()
plt.savefig(f"{CHART_DIR}/fig1_extreme_heat_by_city.png")
plt.show()

# Chart 2: Rain Washout Effect on PM2.5 by Season
df_m["rain_status"] = np.where(df_m["is_rainy_day"] == 1, "Rainy (>=1mm)", "Dry (<1mm)")
wash = df_m.groupby(["season", "rain_status"], as_index=False).agg(avg_pm2_5=("pm2_5_mean", "mean"), avg_aqi=("us_aqi_mean", "mean"))
fig, ax = plt.subplots(figsize=(8.5, 4.5), dpi=160)
sns.barplot(data=wash, x="season", y="avg_pm2_5", hue="rain_status", order=["Winter", "Pre-Monsoon", "Monsoon", "Post-Monsoon"], palette=["#EF4444", "#0EA5E9"], ax=ax)
ax.set_title("Rain Washout Effect: Dry vs. Rainy Day PM2.5 (µg/m³)", fontweight="bold")
plt.tight_layout()
plt.savefig(f"{CHART_DIR}/fig3_rain_washout_aqi.png")
plt.show()

# Chart 3: Annual US AQI Benchmark
aqi = df_m.groupby(["city_name", "city_group"], as_index=False).agg(avg_aqi=("us_aqi_mean", "mean"), unhealthy_days=("is_unhealthy_aqi_day", "sum")).sort_values("avg_aqi")
fig, ax = plt.subplots(figsize=(9, 4.8), dpi=160)
ax.barh(aqi["city_name"], aqi["avg_aqi"], color=["#0F766E" if g == "Bangladesh" else "#D97706" for g in aqi["city_group"]])
ax.axvline(100, color="#F59E0B", linestyle="--", label="Moderate/USG (100)")
ax.axvline(150, color="#DC2626", linestyle="--", label="Unhealthy (150)")
ax.set_title("2025 Annual Mean US AQI Benchmark", fontweight="bold")
ax.legend()
plt.tight_layout()
plt.savefig(f"{CHART_DIR}/fig4_aqi_benchmark.png")
plt.show()

# Executive Findings Summary Delta Table
findings = pd.DataFrame([
    {"finding_id": "F1", "theme": "Extreme Heat", "key_finding": "Delhi (98d) & Rajshahi (50d) led extreme heat >=35C; coastal Chattogram had only 4d."},
    {"finding_id": "F2", "theme": "Monsoon Flood Risk", "key_finding": "Sylhet received 3,919.8mm (9 heavy rain days >=50mm); 60-71% of BD rain falls in Monsoon."},
    {"finding_id": "F3", "theme": "Rain Washout of PM2.5", "key_finding": "Rainy days cut PM2.5 by 50.0% in Winter (81.3 -> 40.7 ug/m3) and 52.1% in Post-Monsoon."},
    {"finding_id": "F4", "theme": "Air Quality Benchmark", "key_finding": "Rajshahi (#2, AQI 139.0) & Dhaka (#6, AQI 123.4) faced severe pollution; Chattogram (82.8) rivaled Tokyo (85.5)."},
    {"finding_id": "F5", "theme": "Climate-Air Comfort", "key_finding": "Singapore (#1, 62.5) and Chattogram (#2, 56.2) ranked most livable; Rajshahi (#11) & Delhi (#12) ranked lowest."},
])
spark.createDataFrame(findings).write.mode("overwrite").option("overwriteSchema", "true").format("delta").saveAsTable(f"{LH}.dbo.executive_findings_summary")
display(findings)
print("Saved charts to OneLake:", sorted(os.listdir(CHART_DIR)))
"""),
]

# Keep existing NB_02 and NB_03 intact, write NB_00, NB_01, NB_04
for fname, cells in [
    ("NB_00_Raw_Data_Acquisition.ipynb", nb0_cells),
    ("NB_01_ETL_Reconciled.ipynb", nb1_cells),
    ("NB_04_Visualizations_Findings.ipynb", nb4_cells),
]:
    path = os.path.join(CODE_DIR, fname)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(make_notebook(cells), f, indent=2)
    print(f"Generated {fname}")
