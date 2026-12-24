"""
03_etl_analytical.py
BDS2203 - Data Processing Course Project
ETL Pipeline 2: Reconciled Database Layer -> Analytical Database Layer

Extracts from Reconciled Layer and builds an analysis-ready Star Schema + Aggregated Marts:
  - dim_city
  - dim_date
  - dim_weather_code
  - fact_daily_weather_aqi (integrated daily weather + air quality + derived KPIs)
  - agg_monthly_city_summary
  - agg_seasonal_climate_aqi
  - agg_extreme_weather_events
"""

import os
import sqlite3
from datetime import datetime
import pandas as pd
import numpy as np

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REC_DIR = os.path.join(BASE_DIR, "data", "reconciled")
ANA_DIR = os.path.join(BASE_DIR, "data", "analytical")
os.makedirs(ANA_DIR, exist_ok=True)


def classify_season(month: int) -> str:
    if month in (12, 1, 2):
        return "Winter"
    elif month in (3, 4, 5):
        return "Pre-Monsoon"
    elif month in (6, 7, 8, 9):
        return "Monsoon"
    else:
        return "Post-Monsoon"


def classify_aqi(aqi: float) -> str:
    if aqi <= 50:
        return "Good"
    elif aqi <= 100:
        return "Moderate"
    elif aqi <= 150:
        return "Unhealthy for Sensitive Groups"
    elif aqi <= 200:
        return "Unhealthy"
    elif aqi <= 300:
        return "Very Unhealthy"
    else:
        return "Hazardous"


def run_etl_analytical():
    run_ts = datetime.now().isoformat(timespec="seconds")
    print(f"=== ETL Pipeline 2 (Analytical Layer) Started: {run_ts} ===")

    # 1. EXTRACT FROM RECONCILED DATABASE
    rec_conn = sqlite3.connect(os.path.join(REC_DIR, "reconciled_weather.db"))
    df_cities = pd.read_sql("SELECT * FROM reconciled_cities", rec_conn)
    df_wmo = pd.read_sql("SELECT * FROM reconciled_wmo_codes", rec_conn)
    df_weather = pd.read_sql("SELECT * FROM reconciled_daily_weather", rec_conn)
    df_aq = pd.read_sql("SELECT * FROM reconciled_daily_air_quality", rec_conn)
    rec_conn.close()

    # 2. BUILD DIMENSION TABLES
    dim_city = df_cities.copy()
    dim_city["city_group"] = np.where(dim_city["is_bangladesh"] == 1, "Bangladesh", "Regional/Global Benchmark")
    dim_city["elevation_band"] = pd.cut(
        dim_city["elevation_m"],
        bins=[-1, 10, 30, 500],
        labels=["Lowland (<=10m)", "Mid-Low (11-30m)", "Elevated (>30m)"]
    ).astype(str)

    dim_weather_code = df_wmo.copy()

    unique_dates = pd.to_datetime(sorted(df_weather["obs_date"].unique()))
    dim_date = pd.DataFrame({"obs_date": unique_dates.strftime("%Y-%m-%d")})
    dim_date["date_key"] = unique_dates.strftime("%Y%m%d").astype(int)
    dim_date["year"] = unique_dates.year
    dim_date["quarter"] = unique_dates.quarter
    dim_date["month_num"] = unique_dates.month
    dim_date["month_name"] = unique_dates.strftime("%B")
    dim_date["month_short"] = unique_dates.strftime("%b")
    dim_date["day_of_week"] = unique_dates.strftime("%A")
    dim_date["is_weekend"] = unique_dates.dayofweek >= 5
    dim_date["season"] = dim_date["month_num"].apply(classify_season)

    # 3. INTEGRATE & TRANSFORM: fact_daily_weather_aqi
    fact = pd.merge(df_weather, df_aq, on=["city_id", "obs_date"], how="inner")
    fact = pd.merge(fact, dim_date[["obs_date", "date_key", "month_num", "season"]], on="obs_date", how="left")

    # Derived meteorological & air quality metrics
    fact["temp_range_c"] = (fact["temperature_2m_max"] - fact["temperature_2m_min"]).round(2)
    fact["heat_stress_delta_c"] = (fact["apparent_temperature_mean"] - fact["temperature_2m_mean"]).round(2)
    fact["is_rainy_day"] = (fact["precipitation_sum"] >= 1.0).astype(int)
    fact["is_heavy_rain_day"] = (fact["precipitation_sum"] >= 50.0).astype(int)
    fact["is_extreme_heat_day"] = (fact["temperature_2m_max"] >= 35.0).astype(int)
    fact["is_unhealthy_aqi_day"] = (fact["us_aqi_mean"] > 150.0).astype(int)
    fact["aqi_category"] = fact["us_aqi_mean"].apply(classify_aqi)

    # Rolling 7-day PM2.5 mean per city
    fact = fact.sort_values(["city_id", "obs_date"]).reset_index(drop=True)
    fact["pm2_5_rolling_7d"] = (
        fact.groupby("city_id")["pm2_5_mean"]
        .transform(lambda s: s.rolling(window=7, min_periods=1).mean())
        .round(2)
    )

    # Daily Comfort Score (0-100: higher = more comfortable weather + cleaner air)
    temp_penalty = (fact["temperature_2m_mean"] - 23.0).abs() * 2.2
    aqi_penalty = (fact["us_aqi_mean"] / 2.5)
    rain_penalty = np.minimum(fact["precipitation_sum"] * 0.4, 20.0)
    fact["comfort_index"] = (100.0 - temp_penalty - aqi_penalty - rain_penalty).clip(lower=0.0, upper=100.0).round(2)

    # 4. AGGREGATED ANALYTICAL MARTS
    fact_enriched = pd.merge(
        fact,
        dim_city[["city_id", "city_name", "country_name", "city_group", "is_bangladesh", "is_coastal"]],
        on="city_id",
        how="left"
    )
    fact_enriched = pd.merge(
        fact_enriched,
        dim_date[["obs_date", "month_name", "month_short"]],
        on="obs_date",
        how="left"
    )

    agg_monthly = fact_enriched.groupby(
        ["city_id", "city_name", "country_name", "city_group", "month_num", "month_name", "month_short", "season"],
        as_index=False
    ).agg(
        days_count=("obs_date", "count"),
        avg_temp_c=("temperature_2m_mean", "mean"),
        max_temp_c=("temperature_2m_max", "max"),
        min_temp_c=("temperature_2m_min", "min"),
        avg_temp_range_c=("temp_range_c", "mean"),
        total_precip_mm=("precipitation_sum", "sum"),
        rainy_days=("is_rainy_day", "sum"),
        heavy_rain_days=("is_heavy_rain_day", "sum"),
        extreme_heat_days=("is_extreme_heat_day", "sum"),
        avg_humidity_pct=("relative_humidity_2m_mean", "mean"),
        avg_wind_kmh=("wind_speed_10m_max", "mean"),
        avg_pm2_5=("pm2_5_mean", "mean"),
        max_pm2_5=("pm2_5_max", "max"),
        avg_us_aqi=("us_aqi_mean", "mean"),
        unhealthy_aqi_days=("is_unhealthy_aqi_day", "sum"),
        avg_comfort_index=("comfort_index", "mean"),
    )
    for col in agg_monthly.select_dtypes(include=[np.number]).columns:
        if col not in ("month_num", "days_count", "rainy_days", "heavy_rain_days", "extreme_heat_days", "unhealthy_aqi_days"):
            agg_monthly[col] = agg_monthly[col].round(2)

    agg_seasonal = fact_enriched.groupby(
        ["city_id", "city_name", "country_name", "city_group", "season"],
        as_index=False
    ).agg(
        days_count=("obs_date", "count"),
        avg_temp_c=("temperature_2m_mean", "mean"),
        avg_apparent_temp_c=("apparent_temperature_mean", "mean"),
        total_precip_mm=("precipitation_sum", "sum"),
        avg_humidity_pct=("relative_humidity_2m_mean", "mean"),
        avg_wind_kmh=("wind_speed_10m_max", "mean"),
        avg_pm2_5=("pm2_5_mean", "mean"),
        avg_us_aqi=("us_aqi_mean", "mean"),
        extreme_heat_days=("is_extreme_heat_day", "sum"),
        heavy_rain_days=("is_heavy_rain_day", "sum"),
        unhealthy_aqi_days=("is_unhealthy_aqi_day", "sum"),
        avg_comfort_index=("comfort_index", "mean"),
    )
    for col in agg_seasonal.select_dtypes(include=[np.number]).columns:
        if col not in ("days_count", "extreme_heat_days", "heavy_rain_days", "unhealthy_aqi_days"):
            agg_seasonal[col] = agg_seasonal[col].round(2)

    agg_extreme = fact_enriched[
        (fact_enriched["is_extreme_heat_day"] == 1) |
        (fact_enriched["is_heavy_rain_day"] == 1) |
        (fact_enriched["is_unhealthy_aqi_day"] == 1)
    ][[
        "obs_date", "city_id", "city_name", "country_name", "season",
        "temperature_2m_max", "precipitation_sum", "us_aqi_mean", "pm2_5_mean",
        "is_extreme_heat_day", "is_heavy_rain_day", "is_unhealthy_aqi_day"
    ]].copy()

    # 5. LOAD TO ANALYTICAL DATABASE (CSV + SQLite mirror of Fabric LH_Analytical_Weather)
    tables = {
        "dim_city": dim_city,
        "dim_date": dim_date,
        "dim_weather_code": dim_weather_code,
        "fact_daily_weather_aqi": fact,
        "agg_monthly_city_summary": agg_monthly,
        "agg_seasonal_climate_aqi": agg_seasonal,
        "agg_extreme_weather_events": agg_extreme,
    }
    db_path = os.path.join(ANA_DIR, "analytical_weather.db")
    conn = sqlite3.connect(db_path)
    for tbl_name, df_tbl in tables.items():
        df_tbl.to_csv(os.path.join(ANA_DIR, f"{tbl_name}.csv"), index=False)
        df_tbl.to_sql(tbl_name, conn, if_exists="replace", index=False)
        print(f"  Loaded {tbl_name}: {len(df_tbl)} rows")
    conn.close()
    print(f"=== ETL Pipeline 2 Complete. Analytical DB saved to {db_path} ===")


if __name__ == "__main__":
    run_etl_analytical()
