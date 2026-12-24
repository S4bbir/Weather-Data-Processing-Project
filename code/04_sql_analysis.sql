-- =============================================================================
-- 04_sql_analysis.sql
-- BDS2203 - Data Processing Course Project
-- Weather Data Processing Project (7 Analytical Research Questions)
-- Standard SQL (PostgreSQL / Microsoft Fabric Spark SQL / SQLite compatible)
-- =============================================================================

-- RQ1: Heat Extremes & Diurnal Temperature Range across 12 Cities (2025)
-- Which cities experienced the highest average temperatures, widest diurnal
-- temperature ranges, and most extreme heat days (>= 35 C) in 2025?
SELECT
    c.city_name,
    c.country_name,
    c.city_group,
    ROUND(AVG(f.temperature_2m_mean), 2) AS avg_temp_c,
    ROUND(MAX(f.temperature_2m_max), 2) AS peak_temp_c,
    ROUND(AVG(f.temp_range_c), 2) AS avg_diurnal_range_c,
    SUM(f.is_extreme_heat_day) AS extreme_heat_days_35c_plus
FROM fact_daily_weather_aqi f
JOIN dim_city c ON f.city_id = c.city_id
GROUP BY c.city_name, c.country_name, c.city_group
ORDER BY extreme_heat_days_35c_plus DESC, avg_temp_c DESC;

-- RQ2: Bangladesh Divisional Rainfall & Monsoon Flood Risk
-- How do annual and monsoon rainfall patterns differ across Bangladesh's
-- 8 divisions, and which divisions face the highest heavy-rain risk (>= 50mm/day)?
SELECT
    c.city_name AS division_city,
    ROUND(SUM(f.precipitation_sum), 1) AS annual_precip_mm,
    ROUND(SUM(CASE WHEN d.season = 'Monsoon' THEN f.precipitation_sum ELSE 0 END), 1) AS monsoon_precip_mm,
    ROUND(100.0 * SUM(CASE WHEN d.season = 'Monsoon' THEN f.precipitation_sum ELSE 0 END) / NULLIF(SUM(f.precipitation_sum), 0), 1) AS monsoon_share_pct,
    SUM(f.is_rainy_day) AS rainy_days,
    SUM(f.is_heavy_rain_day) AS heavy_rain_days_50mm_plus
FROM fact_daily_weather_aqi f
JOIN dim_city c ON f.city_id = c.city_id
JOIN dim_date d ON f.obs_date = d.obs_date
WHERE c.is_bangladesh = 1
GROUP BY c.city_name
ORDER BY annual_precip_mm DESC;

-- RQ3: Rain Washout Effect on Air Quality (PM2.5 & US AQI) by Season
-- Does precipitation significantly reduce PM2.5 and US AQI across seasons?
SELECT
    d.season,
    CASE WHEN f.is_rainy_day = 1 THEN 'Rainy Day (>=1mm)' ELSE 'Dry Day (<1mm)' END AS rain_status,
    COUNT(*) AS city_days,
    ROUND(AVG(f.precipitation_sum), 2) AS avg_precip_mm,
    ROUND(AVG(f.wind_speed_10m_max), 2) AS avg_wind_kmh,
    ROUND(AVG(f.pm2_5_mean), 2) AS avg_pm2_5,
    ROUND(AVG(f.us_aqi_mean), 2) AS avg_us_aqi
FROM fact_daily_weather_aqi f
JOIN dim_date d ON f.obs_date = d.obs_date
GROUP BY d.season, CASE WHEN f.is_rainy_day = 1 THEN 'Rainy Day (>=1mm)' ELSE 'Dry Day (<1mm)' END
ORDER BY d.season, rain_status;

-- RQ4: Bangladesh vs. Regional/Global Benchmarks in Air Quality
-- How do Bangladesh's 8 divisions compare against Kolkata, Delhi, Singapore,
-- and Tokyo in annual PM2.5, US AQI, and Unhealthy+ air quality days (AQI > 150)?
SELECT
    c.city_name,
    c.country_name,
    c.city_group,
    ROUND(AVG(f.pm2_5_mean), 2) AS annual_avg_pm2_5,
    ROUND(MAX(f.pm2_5_max), 2) AS peak_hourly_pm2_5,
    ROUND(AVG(f.us_aqi_mean), 2) AS annual_avg_us_aqi,
    SUM(f.is_unhealthy_aqi_day) AS unhealthy_aqi_days,
    RANK() OVER (ORDER BY AVG(f.us_aqi_mean) DESC) AS pollution_rank
FROM fact_daily_weather_aqi f
JOIN dim_city c ON f.city_id = c.city_id
GROUP BY c.city_name, c.country_name, c.city_group
ORDER BY annual_avg_us_aqi DESC;

-- RQ5: Coastal Proximity & Elevation Effect on Humidity, Wind, and Heat Stress
-- How do coastal proximity and elevation band influence humidity, wind speed,
-- and apparent temperature heat-stress delta?
SELECT
    CASE WHEN c.is_coastal = 1 THEN 'Coastal' ELSE 'Inland' END AS geography_type,
    c.elevation_band,
    COUNT(DISTINCT c.city_id) AS city_count,
    ROUND(AVG(f.temperature_2m_mean), 2) AS avg_temp_c,
    ROUND(AVG(f.apparent_temperature_mean), 2) AS avg_apparent_temp_c,
    ROUND(AVG(f.heat_stress_delta_c), 2) AS avg_heat_stress_delta_c,
    ROUND(AVG(f.relative_humidity_2m_mean), 2) AS avg_humidity_pct,
    ROUND(AVG(f.wind_speed_10m_max), 2) AS avg_max_wind_kmh
FROM fact_daily_weather_aqi f
JOIN dim_city c ON f.city_id = c.city_id
GROUP BY CASE WHEN c.is_coastal = 1 THEN 'Coastal' ELSE 'Inland' END, c.elevation_band
HAVING COUNT(*) >= 365
ORDER BY geography_type, c.elevation_band;

-- RQ6: Seasonal WMO Weather Categories, Solar Radiation & Air Quality
-- Which WMO weather categories dominate each season, and how do solar radiation
-- and AQI vary across weather conditions?
SELECT
    d.season,
    w.weather_category,
    COUNT(*) AS city_days,
    ROUND(AVG(f.temperature_2m_mean), 2) AS avg_temp_c,
    ROUND(AVG(f.shortwave_radiation_sum), 2) AS avg_solar_radiation_mj,
    ROUND(AVG(f.precipitation_sum), 2) AS avg_precip_mm,
    ROUND(AVG(f.us_aqi_mean), 2) AS avg_us_aqi
FROM fact_daily_weather_aqi f
JOIN dim_date d ON f.obs_date = d.obs_date
JOIN dim_weather_code w ON f.weather_code = w.weather_code
GROUP BY d.season, w.weather_category
HAVING COUNT(*) >= 10
ORDER BY d.season, city_days DESC;

-- RQ7: Composite Climate-Air Livability Ranking (Comfort Index)
-- Using a composite Comfort Index balancing moderate temperature, low AQI, and
-- manageable rainfall, which cities rank highest and lowest overall and by season?
WITH city_scores AS (
    SELECT
        c.city_name,
        c.country_name,
        c.city_group,
        ROUND(AVG(f.comfort_index), 2) AS annual_comfort_index,
        ROUND(AVG(CASE WHEN d.season = 'Winter' THEN f.comfort_index END), 2) AS winter_comfort,
        ROUND(AVG(CASE WHEN d.season = 'Monsoon' THEN f.comfort_index END), 2) AS monsoon_comfort,
        ROUND(AVG(f.temperature_2m_mean), 2) AS avg_temp_c,
        ROUND(AVG(f.us_aqi_mean), 2) AS avg_us_aqi
    FROM fact_daily_weather_aqi f
    JOIN dim_city c ON f.city_id = c.city_id
    JOIN dim_date d ON f.obs_date = d.obs_date
    GROUP BY c.city_name, c.country_name, c.city_group
)
SELECT
    RANK() OVER (ORDER BY annual_comfort_index DESC) AS comfort_rank,
    *
FROM city_scores
ORDER BY comfort_rank;
