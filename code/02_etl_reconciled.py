"""
02_etl_reconciled.py
BDS2203 - Data Processing Course Project
ETL Pipeline 1: Raw Data -> Reconciled Database Layer

Performs:
  1. Extraction from 4 raw sources (Open-Meteo Weather JSON, Open-Meteo Air Quality JSON,
     World Bank / City Metadata CSV, WMO Weather Codes JSON)
  2. Data Profiling (row counts, null counts, duplicate checks, numeric ranges)
  3. Cleaning & Standardization (ISO dates, string trimming, type casting, null imputation,
     deduplication on composite keys)
  4. Integration & Referential Integrity Checks
  5. Validation (automated DQ assertions logged to dq_validation_log)
  6. Loading into Reconciled Layer (CSV/Parquet + SQLite/PostgreSQL-compatible DDL)
"""

import json
import os
import sqlite3
from datetime import datetime
import pandas as pd
import numpy as np

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW_DIR = os.path.join(BASE_DIR, "data", "raw")
REC_DIR = os.path.join(BASE_DIR, "data", "reconciled")
os.makedirs(REC_DIR, exist_ok=True)


def profile_dataframe(df: pd.DataFrame, name: str) -> dict:
    return {
        "dataset": name,
        "row_count": int(len(df)),
        "col_count": int(len(df.columns)),
        "total_nulls": int(df.isna().sum().sum()),
        "duplicate_rows": int(df.duplicated().sum()),
    }


def run_etl_reconciled():
    run_ts = datetime.now().isoformat(timespec="seconds")
    print(f"=== ETL Pipeline 1 (Reconciled Layer) Started: {run_ts} ===")

    # 1. EXTRACT
    df_cities_raw = pd.read_csv(os.path.join(RAW_DIR, "cities_metadata.csv"))
    with open(os.path.join(RAW_DIR, "wmo_weather_codes.json"), "r", encoding="utf-8") as f:
        df_wmo_raw = pd.DataFrame(json.load(f))
    with open(os.path.join(RAW_DIR, "raw_weather_2025.json"), "r", encoding="utf-8") as f:
        df_weather_raw = pd.DataFrame(json.load(f))
    with open(os.path.join(RAW_DIR, "raw_air_quality_2025.json"), "r", encoding="utf-8") as f:
        df_aq_raw = pd.DataFrame(json.load(f))

    profiles_before = [
        profile_dataframe(df_cities_raw, "raw_cities_metadata"),
        profile_dataframe(df_wmo_raw, "raw_wmo_weather_codes"),
        profile_dataframe(df_weather_raw, "raw_weather_2025"),
        profile_dataframe(df_aq_raw, "raw_air_quality_2025"),
    ]
    print("Raw Data Profiling:")
    for p in profiles_before:
        print(f"  {p}")

    # 2. CLEAN & STANDARDIZE: Cities
    df_cities = df_cities_raw.copy()
    str_cols = ["city_id", "city_name", "country_code", "division_or_state", "climate_zone",
                "country_name", "continent_region", "income_level", "capital_city"]
    for col in str_cols:
        if col in df_cities.columns:
            df_cities[col] = df_cities[col].astype(str).str.strip()
    df_cities["city_id"] = df_cities["city_id"].str.upper()
    df_cities["country_code"] = df_cities["country_code"].str.upper()
    df_cities["latitude"] = pd.to_numeric(df_cities["latitude"], errors="coerce").round(4)
    df_cities["longitude"] = pd.to_numeric(df_cities["longitude"], errors="coerce").round(4)
    df_cities["elevation_m"] = pd.to_numeric(df_cities["elevation_m"], errors="coerce").fillna(0).astype(int)
    df_cities["population"] = pd.to_numeric(df_cities["population"], errors="coerce").fillna(0).astype(int)
    df_cities["is_coastal"] = df_cities["is_coastal"].astype(bool)
    df_cities["is_bangladesh"] = df_cities["is_bangladesh"].astype(bool)
    df_cities = df_cities.drop_duplicates(subset=["city_id"]).sort_values("city_id").reset_index(drop=True)

    # 3. CLEAN & STANDARDIZE: WMO Weather Codes
    df_wmo = df_wmo_raw.copy()
    df_wmo["weather_code"] = pd.to_numeric(df_wmo["weather_code"], errors="coerce").astype(int)
    df_wmo["weather_description"] = df_wmo["weather_description"].astype(str).str.strip()
    df_wmo["weather_category"] = df_wmo["weather_category"].astype(str).str.strip()
    df_wmo["severity_level"] = pd.to_numeric(df_wmo["severity_level"], errors="coerce").astype(int)
    df_wmo = df_wmo.drop_duplicates(subset=["weather_code"]).sort_values("weather_code").reset_index(drop=True)

    # 4. CLEAN & STANDARDIZE: Daily Weather
    df_weather = df_weather_raw.copy()
    df_weather["city_id"] = df_weather["city_id"].astype(str).str.strip().str.upper()
    df_weather["obs_date"] = pd.to_datetime(df_weather["date"], errors="coerce").dt.strftime("%Y-%m-%d")
    df_weather = df_weather.dropna(subset=["city_id", "obs_date"])
    df_weather = df_weather.drop_duplicates(subset=["city_id", "obs_date"], keep="last")

    weather_num_cols = [
        "temperature_2m_max", "temperature_2m_min", "temperature_2m_mean",
        "apparent_temperature_mean", "precipitation_sum", "rain_sum",
        "wind_speed_10m_max", "relative_humidity_2m_mean", "shortwave_radiation_sum"
    ]
    for col in weather_num_cols:
        df_weather[col] = pd.to_numeric(df_weather[col], errors="coerce")
        # City-level interpolation for any occasional missing sensor day
        df_weather[col] = df_weather.groupby("city_id")[col].transform(
            lambda s: s.interpolate(method="linear").bfill().ffill()
        ).round(2)

    df_weather["weather_code"] = pd.to_numeric(df_weather["weather_code"], errors="coerce").fillna(0).astype(int)
    # Physical sanity bounds
    df_weather["precipitation_sum"] = df_weather["precipitation_sum"].clip(lower=0.0)
    df_weather["rain_sum"] = df_weather["rain_sum"].clip(lower=0.0)
    df_weather["wind_speed_10m_max"] = df_weather["wind_speed_10m_max"].clip(lower=0.0)
    df_weather["relative_humidity_2m_mean"] = df_weather["relative_humidity_2m_mean"].clip(lower=0.0, upper=100.0)

    # Ensure max >= min temperature
    swap_mask = df_weather["temperature_2m_max"] < df_weather["temperature_2m_min"]
    if swap_mask.any():
        df_weather.loc[swap_mask, ["temperature_2m_max", "temperature_2m_min"]] = (
            df_weather.loc[swap_mask, ["temperature_2m_min", "temperature_2m_max"]].values
        )

    # Keep only valid cities (referential integrity)
    valid_city_ids = set(df_cities["city_id"])
    df_weather = df_weather[df_weather["city_id"].isin(valid_city_ids)].copy()
    df_weather = df_weather[[
        "city_id", "obs_date", "weather_code",
        "temperature_2m_max", "temperature_2m_min", "temperature_2m_mean",
        "apparent_temperature_mean", "precipitation_sum", "rain_sum",
        "wind_speed_10m_max", "relative_humidity_2m_mean", "shortwave_radiation_sum",
        "api_timezone"
    ]].sort_values(["city_id", "obs_date"]).reset_index(drop=True)

    # 5. CLEAN & STANDARDIZE: Daily Air Quality
    df_aq = df_aq_raw.copy()
    df_aq["city_id"] = df_aq["city_id"].astype(str).str.strip().str.upper()
    df_aq["obs_date"] = pd.to_datetime(df_aq["date"], errors="coerce").dt.strftime("%Y-%m-%d")
    df_aq = df_aq.dropna(subset=["city_id", "obs_date"])
    df_aq = df_aq.drop_duplicates(subset=["city_id", "obs_date"], keep="last")

    aq_num_cols = [
        "pm2_5_mean", "pm2_5_max", "pm10_mean", "carbon_monoxide_mean",
        "nitrogen_dioxide_mean", "ozone_mean", "us_aqi_mean", "us_aqi_max"
    ]
    for col in aq_num_cols:
        df_aq[col] = pd.to_numeric(df_aq[col], errors="coerce")
        df_aq[col] = df_aq.groupby("city_id")[col].transform(
            lambda s: s.interpolate(method="linear").bfill().ffill()
        ).clip(lower=0.0).round(2)

    df_aq["hourly_obs_count"] = pd.to_numeric(df_aq["hourly_obs_count"], errors="coerce").fillna(0).astype(int)
    df_aq = df_aq[df_aq["city_id"].isin(valid_city_ids)].copy()
    df_aq = df_aq[[
        "city_id", "obs_date", "pm2_5_mean", "pm2_5_max", "pm10_mean",
        "carbon_monoxide_mean", "nitrogen_dioxide_mean", "ozone_mean",
        "us_aqi_mean", "us_aqi_max", "hourly_obs_count"
    ]].sort_values(["city_id", "obs_date"]).reset_index(drop=True)

    # 6. VALIDATION CHECKS
    dq_checks = [
        ("cities_non_empty", len(df_cities) == 12, f"Expected 12 cities, got {len(df_cities)}"),
        ("weather_no_null_keys", int(df_weather[["city_id", "obs_date"]].isna().sum().sum()) == 0, "Null key check"),
        ("aq_no_null_keys", int(df_aq[["city_id", "obs_date"]].isna().sum().sum()) == 0, "Null key check"),
        ("weather_unique_pk", int(df_weather.duplicated(subset=["city_id", "obs_date"]).sum()) == 0, "Composite PK uniqueness"),
        ("aq_unique_pk", int(df_aq.duplicated(subset=["city_id", "obs_date"]).sum()) == 0, "Composite PK uniqueness"),
        ("weather_temp_bounds", bool((df_weather["temperature_2m_max"] >= df_weather["temperature_2m_min"]).all()), "Temp max >= min"),
        ("weather_humidity_bounds", bool(((df_weather["relative_humidity_2m_mean"] >= 0) & (df_weather["relative_humidity_2m_mean"] <= 100)).all()), "Humidity 0-100%"),
        ("aq_non_negative_pm25", bool((df_aq["pm2_5_mean"] >= 0).all()), "PM2.5 >= 0"),
        ("weather_city_fk", bool(df_weather["city_id"].isin(df_cities["city_id"]).all()), "Weather -> Cities FK"),
        ("aq_city_fk", bool(df_aq["city_id"].isin(df_cities["city_id"]).all()), "AQ -> Cities FK"),
        ("weather_wmo_fk", bool(df_weather["weather_code"].isin(df_wmo["weather_code"]).all()), "Weather -> WMO FK"),
    ]
    df_dq = pd.DataFrame([
        {"run_timestamp": run_ts, "check_name": name, "passed": bool(ok), "details": detail}
        for name, ok, detail in dq_checks
    ])
    print("\nData Quality Validation Results:")
    print(df_dq.to_string(index=False))

    # 7. LOAD TO RECONCILED LAYER (CSV + SQLite mirror of Fabric LH_Reconciled_Weather)
    tables = {
        "reconciled_cities": df_cities,
        "reconciled_wmo_codes": df_wmo,
        "reconciled_daily_weather": df_weather,
        "reconciled_daily_air_quality": df_aq,
        "dq_validation_log": df_dq,
    }
    db_path = os.path.join(REC_DIR, "reconciled_weather.db")
    conn = sqlite3.connect(db_path)
    for tbl_name, df_tbl in tables.items():
        df_tbl.to_csv(os.path.join(REC_DIR, f"{tbl_name}.csv"), index=False)
        df_tbl.to_sql(tbl_name, conn, if_exists="replace", index=False)
        print(f"  Loaded {tbl_name}: {len(df_tbl)} rows")
    conn.close()
    print(f"=== ETL Pipeline 1 Complete. Reconciled DB saved to {db_path} ===")


if __name__ == "__main__":
    run_etl_reconciled()
