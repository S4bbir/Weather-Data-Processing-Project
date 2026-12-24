"""
generate_slides.py
BDS2203 - Data Processing Course Project
Generates an executive 10-slide 16:9 PowerPoint presentation (.pptx).
"""

import os
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.enum.shapes import MSO_SHAPE

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CHART_DIR = os.path.join(BASE_DIR, "charts")
PRES_DIR = os.path.join(BASE_DIR, "presentation")
os.makedirs(PRES_DIR, exist_ok=True)
PPTX_PATH = os.path.join(PRES_DIR, "BDS2203_Weather_Data_Processing_Presentation.pptx")

NAVY = RGBColor(15, 44, 89)
TEAL = RGBColor(15, 118, 110)
AMBER = RGBColor(217, 119, 6)
SLATE = RGBColor(30, 41, 59)
MUTED = RGBColor(100, 116, 139)
LIGHT_BG = RGBColor(241, 245, 249)
WHITE = RGBColor(255, 255, 255)

prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)
blank_layout = prs.slide_layouts[6]


def add_header(slide, title, subtitle=""):
    bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(1.05))
    bar.fill.solid()
    bar.fill.fore_color.rgb = NAVY
    bar.line.fill.background()

    accent = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(1.05), Inches(13.333), Inches(0.06))
    accent.fill.solid()
    accent.fill.fore_color.rgb = TEAL
    accent.line.fill.background()

    tb = slide.shapes.add_textbox(Inches(0.6), Inches(0.15), Inches(12.1), Inches(0.55))
    tf = tb.text_frame
    p = tf.paragraphs[0]
    p.text = title
    p.font.name = "Calibri"
    p.font.size = Pt(26)
    p.font.bold = True
    p.font.color.rgb = WHITE

    if subtitle:
        tb2 = slide.shapes.add_textbox(Inches(0.6), Inches(0.66), Inches(12.1), Inches(0.32))
        p2 = tb2.text_frame.paragraphs[0]
        p2.text = subtitle
        p2.font.name = "Calibri"
        p2.font.size = Pt(13)
        p2.font.color.rgb = RGBColor(203, 213, 225)


def add_footer(slide, page_num):
    tb = slide.shapes.add_textbox(Inches(0.6), Inches(7.1), Inches(10), Inches(0.3))
    p = tb.text_frame.paragraphs[0]
    p.text = "BDS2203 – Data Processing | Weather Data Processing Project (Microsoft Fabric)"
    p.font.size = Pt(10)
    p.font.color.rgb = MUTED

    tb_r = slide.shapes.add_textbox(Inches(11.8), Inches(7.1), Inches(0.9), Inches(0.3))
    p_r = tb_r.text_frame.paragraphs[0]
    p_r.text = f"{page_num}"
    p_r.alignment = PP_ALIGN.RIGHT
    p_r.font.size = Pt(10)
    p_r.font.bold = True
    p_r.font.color.rgb = NAVY


def add_bullets(slide, items, left=0.7, top=1.4, width=11.9, height=5.3, font_size=17):
    tb = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    tf = tb.text_frame
    tf.word_wrap = True
    for i, (bold_prefix, text) in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.space_after = Pt(12)
        r1 = p.add_run()
        r1.text = f"▸  {bold_prefix} "
        r1.font.name = "Calibri"
        r1.font.size = Pt(font_size)
        r1.font.bold = True
        r1.font.color.rgb = TEAL
        r2 = p.add_run()
        r2.text = text
        r2.font.name = "Calibri"
        r2.font.size = Pt(font_size)
        r2.font.color.rgb = SLATE


def add_card(slide, left, top, width, height, title, body, fill_color=LIGHT_BG, title_color=NAVY):
    box = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(height))
    box.fill.solid()
    box.fill.fore_color.rgb = fill_color
    box.line.color.rgb = RGBColor(203, 213, 225)
    tf = box.text_frame
    tf.word_wrap = True
    tf.margin_left = Inches(0.18)
    tf.margin_right = Inches(0.18)
    tf.margin_top = Inches(0.14)
    p1 = tf.paragraphs[0]
    p1.text = title
    p1.font.name = "Calibri"
    p1.font.size = Pt(16)
    p1.font.bold = True
    p1.font.color.rgb = title_color
    p1.space_after = Pt(6)
    p2 = tf.add_paragraph()
    p2.text = body
    p2.font.name = "Calibri"
    p2.font.size = Pt(13)
    p2.font.color.rgb = SLATE


# ================= SLIDE 1: TITLE SLIDE =================
s1 = prs.slides.add_slide(blank_layout)
bg = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(7.5))
bg.fill.solid()
bg.fill.fore_color.rgb = NAVY
bg.line.fill.background()

stripe = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(5.8), Inches(13.333), Inches(0.12))
stripe.fill.solid()
stripe.fill.fore_color.rgb = TEAL
stripe.line.fill.background()

tbox = s1.shapes.add_textbox(Inches(0.9), Inches(1.4), Inches(11.5), Inches(3.8))
tf = tbox.text_frame
tf.word_wrap = True
p = tf.paragraphs[0]
p.text = "AMERICAN INTERNATIONAL UNIVERSITY–BANGLADESH (AIUB)"
p.font.size = Pt(15)
p.font.bold = True
p.font.color.rgb = RGBColor(94, 234, 212)
p.space_after = Pt(14)

p2 = tf.add_paragraph()
p2.text = "End-to-End Weather & Air Quality\nData Processing Pipeline"
p2.font.size = Pt(42)
p2.font.bold = True
p2.font.color.rgb = WHITE
p2.space_after = Pt(18)

p3 = tf.add_paragraph()
p3.text = "BDS2203 – Data Processing Course Project  |  Fall 2026–2027\nMicrosoft Fabric Workspace: Weather Data Processing Project"
p3.font.size = Pt(19)
p3.font.color.rgb = RGBColor(203, 213, 225)

mbox = s1.shapes.add_textbox(Inches(0.9), Inches(6.15), Inches(11.5), Inches(0.8))
pm = mbox.text_frame.paragraphs[0]
pm.text = "4 Integrated Real-World Sources  •  Two Database Layers (Reconciled & Analytical)  •  7 SQL Research Questions  •  12 Cities (Full Year 2025)"
pm.font.size = Pt(14)
pm.font.color.rgb = RGBColor(226, 232, 240)

# ================= SLIDE 2: OBJECTIVE & DATA SOURCES =================
s2 = prs.slides.add_slide(blank_layout)
add_header(s2, "Project Objective & 4 Integrated Data Sources", "Unifying meteorological, air quality, geographic, and WMO datasets for 12 cities across 2025")
add_card(s2, 0.6, 1.35, 5.9, 2.55, "1. Open-Meteo Historical Weather API (REST)",
         "• Endpoint: archive-api.open-meteo.com/v1/archive\n• 4,380 daily records (12 cities × 365 days)\n• Max/min/mean temp, apparent temp, precipitation, rain, wind speed, humidity, solar radiation, WMO code")
add_card(s2, 6.8, 1.35, 5.9, 2.55, "2. Open-Meteo Air Quality API (REST)",
         "• Endpoint: air-quality-api.open-meteo.com/v1/air-quality\n• 105,120 hourly observations aggregated to 4,380 daily rows\n• PM2.5, PM10, CO, NO2, Ozone, and US EPA AQI (mean & max)")
add_card(s2, 0.6, 4.15, 5.9, 2.55, "3. World Bank Country API + City Metadata CSV",
         "• Endpoint: api.worldbank.org/v2/country/BD;IN;SG;JP\n• All 8 Bangladesh divisions + Kolkata, Delhi, Singapore, Tokyo\n• Coordinates, elevation, population, Koppen climate zone, coastal flag, WB income & region")
add_card(s2, 6.8, 4.15, 5.9, 2.55, "4. WMO Weather Codes Reference (JSON)",
         "• File: wmo_weather_codes.json (WMO Table 4677)\n• 21 standardized weather codes (0–99)\n• Maps numeric codes to descriptions, categories (Clear, Rain, Thunderstorm), and severity (1–5)")
add_footer(s2, 2)

# ================= SLIDE 3: ARCHITECTURE =================
s3 = prs.slides.add_slide(blank_layout)
add_header(s3, "End-to-End Architecture in Microsoft Fabric", "Two-layer Lakehouse architecture mirroring the BDS2203 pipeline specification")
stages = [
    ("1. Raw Landing", "OneLake Files/raw/\n• Weather JSON/CSV\n• Air Quality JSON/CSV\n• City Metadata CSV\n• WMO Codes JSON"),
    ("2. ETL Pipeline 1", "NB_01_ETL_Reconciled\n• Profiling & Audits\n• ISO Dates & Keys\n• Interpolation & Bounds\n• 11/11 DQ Checks"),
    ("3. Reconciled DB", "LH_Reconciled_Weather\n• reconciled_cities\n• reconciled_wmo_codes\n• daily_weather (4,380)\n• daily_air_quality (4,380)"),
    ("4. ETL Pipeline 2", "NB_02_ETL_Analytical\n• Star Schema Join\n• 7-Day Rolling PM2.5\n• Comfort Index KPI\n• Monthly/Seasonal Marts"),
    ("5. Analytical & BI", "LH_Analytical_Weather\n• 3 Dims + 1 Fact\n• 3 Aggregated Marts\n• 7 SQL Query Tables\n• Power BI & Charts"),
]
for idx, (st_title, st_body) in enumerate(stages):
    left = 0.45 + idx * 2.52
    add_card(s3, left, 1.65, 2.35, 3.6, st_title, st_body, fill_color=LIGHT_BG if idx % 2 == 0 else RGBColor(240, 253, 250), title_color=NAVY if idx % 2 == 0 else TEAL)

add_card(s3, 0.45, 5.55, 12.43, 1.2, "Orchestration & Reproducibility",
         "• Fabric Data Pipeline (PL_Weather_EndToEnd_ETL) orchestrates NB_01 -> NB_02 -> NB_03 sequentially.\n"
         "• Full local Python & SQLite mirror (code/01–05*.py + 04_sql_analysis.sql) ensures 100% offline reproducibility.",
         fill_color=RGBColor(239, 246, 255), title_color=NAVY)
add_footer(s3, 3)

# ================= SLIDE 4: ETL 1 & ETL 2 DETAILS =================
s4 = prs.slides.add_slide(blank_layout)
add_header(s4, "ETL Pipelines: Data Quality & Dimensional Modeling", "From raw heterogeneous API payloads to a validated Star Schema")
add_card(s4, 0.6, 1.4, 5.9, 5.3, "ETL Pipeline 1: Reconciled Layer",
         "• Automated Profiling: Audited 8,760 daily records + 33 reference rows.\n\n"
         "• Standardization: Uppercase city_id (BD-DAC), ISO-8601 obs_date, numeric casting, deduplication on (city_id, obs_date).\n\n"
         "• Physical Sanity Bounds: Humidity [0–100%], Precip/Wind/PM2.5 >= 0, Temp Max >= Temp Min.\n\n"
         "• Validation Log (dq_validation_log): 11 automated PK, FK, null, and range assertions — 100% Passed (11/11).",
         fill_color=LIGHT_BG, title_color=NAVY)
add_card(s4, 6.8, 1.4, 5.9, 5.3, "ETL Pipeline 2: Analytical Layer",
         "• Star Schema: dim_city (12), dim_date (365 with 4 seasons), dim_weather_code (21), fact_daily_weather_aqi (4,380).\n\n"
         "• Feature Engineering:\n"
         "  - Diurnal Temp Range & Heat-Stress Delta\n"
         "  - 7-Day Rolling PM2.5 Average\n"
         "  - EPA US AQI Health Categories\n"
         "  - Composite Climate-Air Comfort Index (0–100)\n\n"
         "• Pre-Aggregated Marts: agg_monthly_city_summary (144), agg_seasonal_climate_aqi (48), agg_extreme_weather_events (1,676).",
         fill_color=RGBColor(240, 253, 250), title_color=TEAL)
add_footer(s4, 4)

# ================= SLIDE 5: RQ1 HEAT EXTREMES =================
s5 = prs.slides.add_slide(blank_layout)
add_header(s5, "RQ1: Extreme Heat Days & Peak Temperatures (2025)", "Inland cities face severe heatwaves while coastal Bangladesh enjoys Bay of Bengal moderation")
s5.shapes.add_picture(os.path.join(CHART_DIR, "fig1_extreme_heat_by_city.png"), Inches(0.5), Inches(1.35), width=Inches(8.2))
add_card(s5, 8.9, 1.5, 3.9, 5.0, "Key Findings (RQ1)",
         "• Delhi led with 98 extreme heat days (>=35°C) and a 43.8°C peak.\n\n"
         "• Rajshahi was Bangladesh's hottest division: 50 extreme heat days (42.1°C peak, 9.54°C diurnal range).\n\n"
         "• Dhaka (47d) and Khulna (44d) followed closely.\n\n"
         "• Coastal Chattogram (4d) & Barishal (5d) had 10× fewer heatwave days.",
         fill_color=LIGHT_BG, title_color=NAVY)
add_footer(s5, 5)

# ================= SLIDE 6: RQ2 MONSOON RAINFALL =================
s6 = prs.slides.add_slide(blank_layout)
add_header(s6, "RQ2: Bangladesh Divisional Rainfall & Monsoon Flood Risk", "60%–71% of Bangladesh's annual rainfall is concentrated in the 4-month Monsoon")
s6.shapes.add_picture(os.path.join(CHART_DIR, "fig2_bd_monsoon_rainfall.png"), Inches(0.5), Inches(1.35), width=Inches(8.2))
add_card(s6, 8.9, 1.5, 3.9, 5.0, "Key Findings (RQ2)",
         "• Sylhet received 3,919.8 mm in 2025 — 2.65× Rajshahi (1,478.6 mm).\n\n"
         "• Flash-Flood Risk: Sylhet (9 days) and Chattogram (6 days) recorded the most heavy-rain days (>=50mm/day).\n\n"
         "• Monsoon Dominance: Khulna (70.7%), Sylhet (69.8%), Barishal (69.5%), and Chattogram (69.0%) received ~70% of annual rain in Jun–Sep.",
         fill_color=LIGHT_BG, title_color=NAVY)
add_footer(s6, 6)

# ================= SLIDE 7: RQ3 RAIN WASHOUT EFFECT =================
s7 = prs.slides.add_slide(blank_layout)
add_header(s7, "RQ3: Precipitation Washout Effect on Air Pollution", "Cross-source integration quantifies how rainfall slashes PM2.5 by 35%–52% across all seasons")
s7.shapes.add_picture(os.path.join(CHART_DIR, "fig3_rain_washout_aqi.png"), Inches(0.5), Inches(1.35), width=Inches(12.3))
add_card(s7, 0.5, 5.95, 12.3, 0.95, "Key Insight (RQ3)",
         "Winter dry days averaged 81.27 µg/m³ PM2.5 (AQI 161.5) vs. 40.65 µg/m³ on rainy days (-50.0%). Post-Monsoon rainfall cut PM2.5 by 52.1% (59.25 -> 28.41 µg/m³).",
         fill_color=RGBColor(240, 253, 250), title_color=TEAL)
add_footer(s7, 7)

# ================= SLIDE 8: RQ4 AQI BENCHMARK =================
s8 = prs.slides.add_slide(blank_layout)
add_header(s8, "RQ4: Air Quality — Bangladesh vs. Regional & Global Benchmarks", "Indo-Gangetic cities face chronic unhealthy air, while coastal Chattogram rivals Tokyo")
s8.shapes.add_picture(os.path.join(CHART_DIR, "fig4_aqi_benchmark.png"), Inches(0.5), Inches(1.35), width=Inches(8.2))
add_card(s8, 8.9, 1.5, 3.9, 5.0, "Key Findings (RQ4)",
         "• Delhi ranked #1 most polluted (AQI 198.6, 276 unhealthy days).\n\n"
         "• Rajshahi (#2, AQI 139.0, 193 unhealthy days) surpassed Kolkata (#3) and Dhaka (#6, AQI 123.4, 139 days).\n\n"
         "• Chattogram (AQI 82.8) was Bangladesh's cleanest city — comparable to Tokyo (85.5), behind Singapore (66.1).",
         fill_color=LIGHT_BG, title_color=NAVY)
add_footer(s8, 8)

# ================= SLIDE 9: RQ5-RQ7 LIVABILITY & SEASONAL TRENDS =================
s9 = prs.slides.add_slide(blank_layout)
add_header(s9, "RQ5–RQ7: Seasonal Coupling & Climate–Air Comfort Index", "Coastal humidity raises apparent heat (+3.9°C to +5.0°C), yet cleaner air boosts livability")
s9.shapes.add_picture(os.path.join(CHART_DIR, "fig5_monthly_temp_aqi_trends.png"), Inches(0.45), Inches(1.35), width=Inches(6.2))
s9.shapes.add_picture(os.path.join(CHART_DIR, "fig6_comfort_index_ranking.png"), Inches(6.8), Inches(1.35), width=Inches(6.05))
add_card(s9, 0.45, 5.55, 12.4, 1.3, "Composite Comfort Ranking (RQ7)",
         "• Top Livability: #1 Singapore (62.53) and #2 Chattogram (56.17) — balanced temperatures and cleaner air.\n"
         "• Lowest Livability: #11 Rajshahi (32.64) and #12 Delhi (18.16) — compounded pre-monsoon heatwaves + severe winter smog.",
         fill_color=LIGHT_BG, title_color=NAVY)
add_footer(s9, 9)

# ================= SLIDE 10: CONCLUSION & RECOMMENDATIONS =================
s10 = prs.slides.add_slide(blank_layout)
add_header(s10, "Conclusions, Policy Recommendations & Live Demo", "Actionable insights powered by an end-to-end Microsoft Fabric analytics pipeline")
add_bullets(s10, [
    ("End-to-End Engineering:", "Built a fully reproducible two-layer pipeline in Microsoft Fabric (LH_Reconciled_Weather -> LH_Analytical_Weather) integrating 4 real-world sources with 11/11 validated DQ checks."),
    ("Heatwave Mitigation:", "Prioritize urban cooling & early-warning alerts in Rajshahi (50d >=35°C), Dhaka (47d), and Khulna (44d) during Pre-Monsoon (Mar–May)."),
    ("Monsoon Flood Readiness:", "Focus drainage and flash-flood telemetry on Sylhet (3,920 mm, 9 heavy rain days) and Chattogram (6 heavy rain days)."),
    ("Winter Air-Quality Action:", "Enforce seasonal emission controls in Rajshahi, Rangpur, Mymensingh, and Dhaka during dry winter months when PM2.5 doubles (AQI > 160)."),
    ("Thank You & Questions:", "Ready to demonstrate the live Microsoft Fabric Workspace, Notebooks, Lakehouse Tables, SQL Queries, and Power BI Report."),
], font_size=16)
add_footer(s10, 10)

prs.save(PPTX_PATH)
print(f"Presentation saved: {PPTX_PATH}")
