# Weather Data Processing Project — End-to-End Analytics Pipeline

**Course:** BDS2203 – Data Processing (American International University–Bangladesh, Fall 2026–2027)  
**Platform:** Microsoft Fabric (`Weather Data Processing Project` workspace) + Local Reproducible Python/SQL Pipeline

---

## 1. Project Overview
This project implements an end-to-end data processing and analytics pipeline integrating **four distinct real-world data sources** covering full-year **2025** daily weather, air quality, geographic/demographic metadata, and WMO weather classification codes across **12 cities** (all **8 Bangladesh divisional headquarters** plus **4 regional/global benchmark cities**: Kolkata, Delhi, Singapore, and Tokyo).

## 2. Data Sources (4 Meaningfully Integrated Sources)
1. **Open-Meteo Historical Weather Archive REST API** (`https://archive-api.open-meteo.com/v1/archive`)  
   - 4,380 daily meteorological records (365 days × 12 cities) including max/min/mean temperature, apparent temperature, precipitation, rain, max wind speed, humidity, shortwave solar radiation, and WMO weather code.
2. **Open-Meteo Air Quality REST API** (`https://air-quality-api.open-meteo.com/v1/air-quality`)  
   - 105,120 hourly observations aggregated into 4,380 daily city air quality records (`pm2_5`, `pm10`, `carbon_monoxide`, `nitrogen_dioxide`, `ozone`, `us_aqi`).
3. **World Bank Country Metadata REST API + City Metadata CSV** (`https://api.worldbank.org/v2/country/BD;IN;SG;JP?format=json` + `data/raw/cities_metadata.csv`)  
   - City coordinates, elevation, population, Köppen climate zone, coastal indicator, and World Bank country region/income level.
4. **WMO Weather Interpretation Codes JSON** (`data/raw/wmo_weather_codes.json`)  
   - Standardized WMO weather code lookup mapping numeric codes (0–99) to weather descriptions, categories, and severity levels.

## 3. Architecture (Two Database Layers)
Implemented both in **Microsoft Fabric** and mirrored locally in SQLite/CSV:

- **Reconciled Layer (`LH_Reconciled_Weather` / `data/reconciled/reconciled_weather.db`):**
  - `reconciled_cities` (12 rows)
  - `reconciled_wmo_codes` (21 rows)
  - `reconciled_daily_weather` (4,380 rows)
  - `reconciled_daily_air_quality` (4,380 rows)
  - `dq_validation_log` (11 automated data quality checks — 100% passed)
- **Analytical Layer (`LH_Analytical_Weather` / `data/analytical/analytical_weather.db`):**
  - Star Schema Dimensions: `dim_city` (12), `dim_date` (365), `dim_weather_code` (21)
  - Integrated Fact Table: `fact_daily_weather_aqi` (4,380 rows with derived KPIs: diurnal temperature range, heat-stress delta, 7-day rolling PM2.5, EPA AQI category, extreme event flags, and Composite Comfort Index)
  - Aggregated Marts: `agg_monthly_city_summary` (144), `agg_seasonal_climate_aqi` (48), `agg_extreme_weather_events` (1,676)
  - Materialized SQL Research Results: `sql_rq1_heat_extremes` through `sql_rq7_livability_ranking`

## 4. Folder Structure
```text
Data Processing/
├── code/
│   ├── 01_data_acquisition.py          # Fetches all 4 raw sources
│   ├── 02_etl_reconciled.py            # ETL Pipeline 1 -> Reconciled DB
│   ├── 03_etl_analytical.py            # ETL Pipeline 2 -> Analytical DB
│   ├── 04_sql_analysis.sql             # 7 SQL research queries (JOIN, GROUP BY, CTE, Window)
│   ├── 04_sql_analysis.py              # Executes SQL queries & exports CSVs
│   ├── 05_visualizations.py            # Generates 6 publication-quality figures
│   ├── NB_01_ETL_Reconciled.ipynb      # Microsoft Fabric PySpark Notebook 1
│   ├── NB_02_ETL_Analytical.ipynb      # Microsoft Fabric PySpark Notebook 2
│   └── NB_03_SQL_Analysis.ipynb        # Microsoft Fabric Spark SQL Notebook 3
├── data/
│   ├── raw/                            # Collected source CSV & JSON files
│   ├── reconciled/                     # Reconciled tables (CSV + SQLite DB)
│   └── analytical/                     # Star schema, marts, and SQL results
├── charts/                             # 6 high-resolution analytical charts (PNG)
├── report/                             # Max 7-page PDF project report
├── presentation/                       # Project presentation slides (PPTX)
└── README.md
```

## 5. How to Reproduce Locally
```powershell
python code/01_data_acquisition.py
python code/02_etl_reconciled.py
python code/03_etl_analytical.py
python code/04_sql_analysis.py
python code/05_visualizations.py
```

## 6. Microsoft Fabric Artifacts (`Weather Data Processing Project`)
- Lakehouses: `LH_Reconciled_Weather`, `LH_Analytical_Weather` (with SQL analytics endpoints)
- PySpark Notebooks: `NB_01_ETL_Reconciled`, `NB_02_ETL_Analytical`, `NB_03_SQL_Analysis`
- Orchestration Pipeline: `PL_Weather_EndToEnd_ETL`
- Interactive Report: `Weather_Analytics_Dashboard` (Power BI)
