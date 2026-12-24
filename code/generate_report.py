"""
generate_report.py
BDS2203 - Data Processing Course Project
Generates a 6-page academic report matching the exact coloring, table formatting,
font styling (Steel-Blue sans-serif headings + Times-Roman serif body + inline
Courier code + soft pale-blue tables + side-by-side Seaborn charts) of the
reference report ("Hotel Bookings in Bangladesh"), with live Fabric screenshot
and clickable reference links.
"""

import os
import sqlite3
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image, PageBreak
)
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_JUSTIFY

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ANA_DIR = os.path.join(BASE_DIR, "data", "analytical")
RES_DIR = os.path.join(ANA_DIR, "sql_results")
RFIG_DIR = os.path.join(BASE_DIR, "charts", "report_figs")
REPORT_DIR = os.path.join(BASE_DIR, "report")
os.makedirs(RFIG_DIR, exist_ok=True)
os.makedirs(REPORT_DIR, exist_ok=True)
PDF_PATH = os.path.join(REPORT_DIR, "BDS2203_Weather_Data_Processing_Report.pdf")

# Exact reference palette ("Hotel Bookings in Bangladesh")
STEEL_BLUE = colors.HexColor("#356598")
TBL_HEAD_BG = colors.HexColor("#DCE6F1")
TBL_BORDER = colors.HexColor("#BFBFBF")
BLACK = colors.black


def make_styled_charts():
    """Generate clean Seaborn charts in the reference report's muted steel-blue & sage-green style."""
    sns.set_theme(style="whitegrid", font_scale=0.88)
    plt.rcParams["axes.edgecolor"] = "#CBD5E1"
    plt.rcParams["axes.linewidth"] = 0.8
    plt.rcParams["text.color"] = "#1F2937"
    plt.rcParams["axes.labelcolor"] = "#1F2937"
    plt.rcParams["xtick.color"] = "#374151"
    plt.rcParams["ytick.color"] = "#374151"

    rq1 = pd.read_csv(os.path.join(RES_DIR, "rq1_result.csv"))
    rq2 = pd.read_csv(os.path.join(RES_DIR, "rq2_result.csv"))
    rq3 = pd.read_csv(os.path.join(RES_DIR, "rq3_result.csv"))
    rq4 = pd.read_csv(os.path.join(RES_DIR, "rq4_result.csv"))
    rq7 = pd.read_csv(os.path.join(RES_DIR, "rq7_result.csv"))

    conn = sqlite3.connect(os.path.join(ANA_DIR, "analytical_weather.db"))
    df_monthly = pd.read_sql("SELECT * FROM agg_monthly_city_summary", conn)
    conn.close()

    # PAIR 1 (Page 3): Extreme Heat Days (Steel Blue) | BD Divisional Rainfall (Sage Green)
    fig, axes = plt.subplots(1, 2, figsize=(10.2, 3.35), dpi=220)

    r1 = rq1.head(10).sort_values("extreme_heat_days_35c_plus", ascending=True)
    axes[0].barh(r1["city_name"], r1["extreme_heat_days_35c_plus"], color="#4C72B0", height=0.68)
    axes[0].set_title("Extreme heat days (>= 35°C) by city", fontsize=9.8, fontweight="normal", pad=6)
    axes[0].set_xlabel("Days (>= 35°C)", fontsize=8.5)
    axes[0].tick_params(labelsize=8.0)

    r2 = rq2.sort_values("annual_precip_mm", ascending=True)
    axes[1].barh(r2["division_city"], r2["annual_precip_mm"], color="#55A868", height=0.68)
    axes[1].set_title("Bangladesh divisional annual rainfall (2025)", fontsize=9.8, fontweight="normal", pad=6)
    axes[1].set_xlabel("Total precipitation (mm)", fontsize=8.5)
    axes[1].tick_params(labelsize=8.0)

    plt.tight_layout(w_pad=2.2)
    plt.savefig(os.path.join(RFIG_DIR, "pair1_heat_rain.png"))
    plt.close()

    # PAIR 2 (Page 4): Annual US AQI Benchmark (Muted Steel Blue) | Seasonal Rain Washout PM2.5 (Teal Pair)
    fig, axes = plt.subplots(1, 2, figsize=(10.2, 3.45), dpi=220)

    r4 = rq4.sort_values("annual_avg_us_aqi", ascending=True)
    axes[0].barh(r4["city_name"], r4["annual_avg_us_aqi"], color="#4C72B0", height=0.68)
    axes[0].axvline(100, color="#DD8452", linestyle="--", linewidth=1.0, label="USG (100)")
    axes[0].axvline(150, color="#C44E52", linestyle="--", linewidth=1.0, label="Unhealthy (150)")
    axes[0].set_title("Annual mean US AQI across 12 cities", fontsize=9.8, pad=6)
    axes[0].set_xlabel("Mean US AQI", fontsize=8.5)
    axes[0].tick_params(labelsize=8.0)
    axes[0].legend(fontsize=7.2, frameon=True, loc="lower right")

    season_order = ["Winter", "Pre-Monsoon", "Monsoon", "Post-Monsoon"]
    rq3["season"] = pd.Categorical(rq3["season"], categories=season_order, ordered=True)
    rq3 = rq3.sort_values(["season", "rain_status"])
    dry = rq3[rq3["rain_status"].str.startswith("Dry")].set_index("season")["avg_pm2_5"]
    rain = rq3[rq3["rain_status"].str.startswith("Rainy")].set_index("season")["avg_pm2_5"]
    x = np.arange(len(season_order))
    w = 0.36
    axes[1].bar(x - w/2, [dry[s] for s in season_order], width=w, color="#4C72B0", label="Dry (<1 mm)")
    axes[1].bar(x + w/2, [rain[s] for s in season_order], width=w, color="#64B5A6", label="Rainy (>=1 mm)")
    axes[1].set_xticks(x)
    axes[1].set_xticklabels(season_order, fontsize=8.0)
    axes[1].set_title("Seasonal rain washout effect on PM2.5", fontsize=9.8, pad=6)
    axes[1].set_ylabel("Mean PM2.5 (µg/m³)", fontsize=8.5)
    axes[1].legend(fontsize=7.5, frameon=True, loc="upper right")

    plt.tight_layout(w_pad=2.2)
    plt.savefig(os.path.join(RFIG_DIR, "pair2_aqi_washout.png"))
    plt.close()

    # PAIR 3 (Page 5): Monthly AQI Trajectory (Lines) | Composite Comfort Index (Teal/Blue Gradient)
    fig, axes = plt.subplots(1, 2, figsize=(10.2, 3.4), dpi=220)

    sel_cities = ["Delhi", "Rajshahi", "Dhaka", "Chattogram", "Singapore"]
    pal = {"Delhi": "#C44E52", "Rajshahi": "#DD8452", "Dhaka": "#4C72B0", "Chattogram": "#55A868", "Singapore": "#8172B3"}
    df_m = df_monthly[df_monthly["city_name"].isin(sel_cities)].sort_values("month_num")
    for city in sel_cities:
        sub = df_m[df_m["city_name"] == city]
        axes[0].plot(sub["month_num"], sub["avg_us_aqi"], marker="o", markersize=3.5, linewidth=1.7, label=city, color=pal[city])
    axes[0].set_xticks(range(1, 13))
    axes[0].set_xticklabels(["J", "F", "M", "A", "M", "J", "J", "A", "S", "O", "N", "D"], fontsize=8.0)
    axes[0].set_title("Monthly US AQI cycle across key cities", fontsize=9.8, pad=6)
    axes[0].set_ylabel("Mean US AQI", fontsize=8.5)
    axes[0].set_xlabel("Month (2025)", fontsize=8.5)
    axes[0].legend(fontsize=7.3, frameon=True, loc="upper center", ncol=2)

    r7 = rq7.sort_values("annual_comfort_index", ascending=True)
    bar_colors = sns.color_palette("crest", len(r7))
    axes[1].barh(r7["city_name"], r7["annual_comfort_index"], color=bar_colors, height=0.68)
    axes[1].set_title("Composite Climate–Air Comfort Index (0–100)", fontsize=9.8, pad=6)
    axes[1].set_xlabel("Annual Comfort Index (higher = better)", fontsize=8.5)
    axes[1].tick_params(labelsize=8.0)

    plt.tight_layout(w_pad=2.2)
    plt.savefig(os.path.join(RFIG_DIR, "pair3_trends_comfort.png"))
    plt.close()


# =============================================================================
# REPORTLAB STYLES MATCHING "Hotel Bookings in Bangladesh"
# =============================================================================
styles = getSampleStyleSheet()
styles.add(ParagraphStyle("DocTitle", fontName="Helvetica-Bold", fontSize=14.5, leading=18, textColor=STEEL_BLUE, alignment=TA_CENTER, spaceAfter=3))
styles.add(ParagraphStyle("DocSub", fontName="Helvetica-Bold", fontSize=9.2, leading=12, textColor=STEEL_BLUE, alignment=TA_CENTER, spaceAfter=3))
styles.add(ParagraphStyle("DocTeam", fontName="Helvetica", fontSize=7.4, leading=10, textColor=BLACK, alignment=TA_CENTER, spaceAfter=9))
styles.add(ParagraphStyle("SecH1", fontName="Helvetica-Bold", fontSize=11.0, leading=14, textColor=STEEL_BLUE, spaceBefore=8, spaceAfter=4, keepWithNext=True))
styles.add(ParagraphStyle("SecH2", fontName="Helvetica-Bold", fontSize=9.5, leading=12.5, textColor=STEEL_BLUE, spaceBefore=6, spaceAfter=3, keepWithNext=True))
styles.add(ParagraphStyle("SerifBody", fontName="Times-Roman", fontSize=9.3, leading=12.8, textColor=BLACK, alignment=TA_JUSTIFY, spaceAfter=4.5))
styles.add(ParagraphStyle("SerifBullet", fontName="Times-Roman", fontSize=9.1, leading=12.4, textColor=BLACK, leftIndent=14, bulletIndent=5, spaceAfter=2.5))
styles.add(ParagraphStyle("FigCap", fontName="Times-Italic", fontSize=8.0, leading=10.5, textColor=BLACK, alignment=TA_CENTER, spaceBefore=2, spaceAfter=5))


def code_span(text: str) -> str:
    return f'<font name="Courier" size="8.2">{text}</font>'


def styled_table(data, col_widths, font_size=7.8, right_align_cols=None):
    right_align_cols = set(right_align_cols or [])
    wrapped = []
    for r_idx, row in enumerate(data):
        row_cells = []
        for c_idx, cell in enumerate(row):
            align = 2 if c_idx in right_align_cols else 0  # TA_RIGHT=2, TA_LEFT=0
            fn = "Helvetica-Bold" if r_idx == 0 else "Helvetica"
            st = ParagraphStyle(f"TC_{r_idx}_{c_idx}", fontName=fn, fontSize=font_size, leading=font_size + 2.3, textColor=BLACK, alignment=align)
            safe = str(cell).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
            row_cells.append(Paragraph(safe, st))
        wrapped.append(row_cells)

    tbl = Table(wrapped, colWidths=col_widths, repeatRows=1)
    tbl.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), TBL_HEAD_BG),
        ("BACKGROUND", (0, 1), (-1, -1), colors.white),
        ("GRID", (0, 0), (-1, -1), 0.45, TBL_BORDER),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("LEFTPADDING", (0, 0), (-1, -1), 4.5),
        ("RIGHTPADDING", (0, 0), (-1, -1), 4.5),
        ("TOPPADDING", (0, 0), (-1, -1), 3.0),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 3.0),
    ]))
    return tbl


def draw_page_number(canvas, doc):
    canvas.saveState()
    canvas.setFont("Times-Roman", 9.0)
    canvas.setFillColor(BLACK)
    canvas.drawCentredString(A4[0] / 2.0, 11 * mm, f"{doc.page}")
    canvas.restoreState()


def build_pdf():
    make_styled_charts()

    conn = sqlite3.connect(os.path.join(ANA_DIR, "analytical_weather.db"))
    df_fact = pd.read_sql("SELECT * FROM fact_daily_weather_aqi", conn)
    conn.close()

    rq1 = pd.read_csv(os.path.join(RES_DIR, "rq1_result.csv"))
    rq2 = pd.read_csv(os.path.join(RES_DIR, "rq2_result.csv"))
    rq4 = pd.read_csv(os.path.join(RES_DIR, "rq4_result.csv"))
    rq5 = pd.read_csv(os.path.join(RES_DIR, "rq5_result.csv"))

    doc = SimpleDocTemplate(
        PDF_PATH, pagesize=A4,
        leftMargin=16 * mm, rightMargin=16 * mm,
        topMargin=14 * mm, bottomMargin=16 * mm,
    )
    W = A4[0] - 32 * mm
    story = []

    # ======================= PAGE 1: OBJECTIVE, PIPELINE & DATA PREPARATION =======================
    story.append(Paragraph("Weather &amp; Air Quality in 2025: Data Cleaning, ETL and SQL Analysis", styles["DocTitle"]))
    story.append(Paragraph("End-to-End Multi-Source Data Processing Pipeline in Microsoft Fabric", styles["DocSub"]))
    story.append(Paragraph("Md Sabbir Hossan (25-61192-1)  •  MD SADAT HOSSAIN ECON (25-61409-1)", styles["DocTeam"]))

    story.append(Paragraph("1. Dataset and Objective", styles["SecH1"]))
    story.append(Paragraph(
        f"Four real-world data sources covering full-year 2025 ({code_span('2025-01-01')} to {code_span('2025-12-31')}) "
        f"are integrated across 12 cities — all eight Bangladesh divisional headquarters (Dhaka, Chattogram, Sylhet, "
        f"Rajshahi, Khulna, Barishal, Rangpur, Mymensingh) plus four regional/global benchmark cities (Kolkata, Delhi, "
        f"Singapore, Tokyo). Daily meteorological records ({code_span('raw_weather_2025.csv')}, 4,380 rows) from the "
        f"Open-Meteo Archive REST API are combined with hourly air quality observations aggregated to daily metrics "
        f"({code_span('raw_air_quality_2025.csv')}, 4,380 rows from 105,120 hourly readings), World Bank country and "
        f"city geography metadata ({code_span('cities_metadata.csv')}, 12 rows), and WMO weather interpretation codes "
        f"({code_span('wmo_weather_codes.json')}, 21 rows).",
        styles["SerifBody"]
    ))
    story.append(Paragraph(
        f"The objective is to build an end-to-end Microsoft Fabric pipeline ({code_span('PL_Weather_EndToEnd_ETL')}) "
        f"spanning two validated database layers — {code_span('LH_Reconciled_Weather')} and "
        f"{code_span('LH_Analytical_Weather')} — and answer seven SQL research questions on extreme heat, monsoon flood "
        f"risk, precipitation washout of {code_span('pm2_5_mean')}, air quality benchmarks, coastal heat stress, and "
        f"composite climate–air livability.",
        styles["SerifBody"]
    ))

    story.append(Image(os.path.join(RFIG_DIR, "fabric_pipeline_live.png"), width=W * 0.96, height=W * 0.96 * (555.0 / 1345.0)))
    story.append(Paragraph(
        "Figure 1. Live 5-stage Microsoft Fabric pipeline (PL_Weather_EndToEnd_ETL) executed end-to-end with 100% success.",
        styles["FigCap"]
    ))

    story.append(Paragraph("2. Data Preparation and Cleaning (ETL Pipeline 1 → 4,380 Integrated City-Days)", styles["SecH1"]))
    story.append(styled_table([
        ["Issue / Validation Check", "Fix Applied in NB_01_ETL_Reconciled", "Result"],
        ["Heterogeneous source keys", "Trimmed whitespace, uppercased city_id (BD-DAC), parsed ISO obs_date", "100% standardized keys across all 4 sources"],
        ["Hourly vs. daily granularity", "Grouped 105,120 hourly AQ rows by (city_id, date) into mean & max", "4,380 daily AQ rows aligned 1:1 with weather"],
        ["Composite key duplicates", "Deduplicated weather and air quality tables on (city_id, obs_date)", "0 duplicate city-day records retained"],
        ["Missing / numeric parsing", "Numeric coercion + city-grouped linear interpolation fallback", "0 null values in analytical fact columns"],
        ["Physical sanity bounds", "Clipped humidity [0–100%], precip/wind/PM2.5 >= 0; max >= min temp", "100% of observations within physical bounds"],
        ["Referential integrity", "Validated city_id against cities and weather_code against WMO lookup", "11/11 automated checks passed (dq_validation_log)"],
    ], col_widths=[W * 0.25, W * 0.44, W * 0.31], font_size=7.6))
    story.append(Spacer(1, 5))
    story.append(Paragraph(
        f"<b>Interpretation:</b> Every meteorological and pollutant variable passes automated range, primary-key, and "
        f"foreign-key assertions logged in {code_span('LH_Reconciled_Weather.dbo.dq_validation_log')}. All 4,380 daily "
        f"weather rows and 4,380 daily air quality rows are retained cleanly without fabricating synthetic observations.",
        styles["SerifBody"]
    ))

    # ======================= PAGE 2: ARCHITECTURE, SCHEMA & DESCRIPTIVE STATS =======================
    story.append(PageBreak())
    story.append(Paragraph("3. Two-Layer Database Architecture and Analytical Model", styles["SecH1"]))
    story.append(Paragraph(
        f"ETL Pipeline 2 ({code_span('NB_02_ETL_Analytical')}) reads exclusively from {code_span('LH_Reconciled_Weather.dbo.*')}, "
        f"reshaping the normalized tables into a conformed Star Schema plus three pre-aggregated analytical marts inside "
        f"{code_span('LH_Analytical_Weather.dbo.*')}. Derived metrics include diurnal temperature spread "
        f"({code_span('temp_range_c')}), perceived heat-stress delta ({code_span('heat_stress_delta_c')}), 7-day rolling "
        f"PM2.5 ({code_span('pm2_5_rolling_7d')}), EPA AQI health tiers, extreme event indicators, and a 0–100 "
        f"{code_span('comfort_index')}.",
        styles["SerifBody"]
    ))
    story.append(styled_table([
        ["Database Layer", "Table Name", "Rows", "Key / Grain", "Analytical Role"],
        ["Reconciled", "reconciled_cities / reconciled_wmo_codes", "12 / 21", "city_id / weather_code", "Cleaned geographic, World Bank & WMO lookups"],
        ["Reconciled", "reconciled_daily_weather", "4,380", "(city_id, obs_date)", "Validated daily meteorological measurements"],
        ["Reconciled", "reconciled_daily_air_quality", "4,380", "(city_id, obs_date)", "Validated daily pollutant & US AQI metrics"],
        ["Reconciled", "dq_validation_log", "11", "(run_ts, check_name)", "Automated ETL 1 data quality audit log (11/11 pass)"],
        ["Analytical", "dim_city / dim_date / dim_weather_code", "12 / 365 / 21", "Conformed dimensions", "City groups, elevation bands, 4 South Asian seasons"],
        ["Analytical", "fact_daily_weather_aqi", "4,380", "(city_id, obs_date)", "Integrated daily weather + AQ fact & derived KPIs"],
        ["Analytical", "agg_monthly_city_summary", "144", "(city_id, month_num)", "Monthly KPI mart for seasonal trend analysis"],
        ["Analytical", "agg_seasonal_climate_aqi", "48", "(city_id, season)", "Seasonal climate vs. air pollution summary"],
        ["Analytical", "agg_extreme_weather_events", "1,676", "(city_id, obs_date)", "Filtered extreme heat, heavy rain & high AQI days"],
    ], col_widths=[W * 0.13, W * 0.30, W * 0.09, W * 0.18, W * 0.30], font_size=7.4, right_align_cols={2}))

    story.append(Spacer(1, 4))
    story.append(Image(os.path.join(RFIG_DIR, "fabric_lineage_live.png"), width=W * 0.68, height=W * 0.68 * (753.0 / 852.0)))
    story.append(Paragraph(
        "Figure 2. Live Microsoft Fabric workspace Lineage view showing dependencies across LH_Reconciled_Weather, "
        "LH_Analytical_Weather, SQL analytics endpoints, all five notebooks, and PL_Weather_EndToEnd_ETL.",
        styles["FigCap"]
    ))
    story.append(Paragraph(
        f"<b>Interpretation:</b> Fabric's automatic lineage graph confirms strict two-layer separation: "
        f"{code_span('LH_Reconciled_Weather')} feeds {code_span('NB_00_Raw_Data_Acquisition')}, "
        f"{code_span('NB_01_ETL_Reconciled')}, and {code_span('NB_02_ETL_Analytical')}, while "
        f"{code_span('LH_Analytical_Weather')} bridges {code_span('NB_02_ETL_Analytical')} to "
        f"{code_span('NB_03_SQL_Analysis')}, {code_span('NB_04_Visualizations_Findings')}, and its SQL analytics "
        f"endpoint — all orchestrated by {code_span('PL_Weather_EndToEnd_ETL')}.",
        styles["SerifBody"]
    ))

    # ======================= PAGE 3: DESCRIPTIVE STATS + RQ1/RQ2 =======================
    story.append(PageBreak())
    story.append(Paragraph("4. Exploratory Data Analysis", styles["SecH1"]))
    story.append(Paragraph("4.1 Descriptive statistics across 4,380 city-days (2025)", styles["SecH2"]))

    stat_cols = [
        ("temperature_2m_mean", "Mean temp (°C)"),
        ("temperature_2m_max", "Max temp (°C)"),
        ("temp_range_c", "Diurnal range (°C)"),
        ("precipitation_sum", "Daily precip (mm)"),
        ("relative_humidity_2m_mean", "Humidity (%)"),
        ("wind_speed_10m_max", "Max wind (km/h)"),
        ("pm2_5_mean", "Mean PM2.5 (µg/m³)"),
        ("us_aqi_mean", "Mean US AQI"),
        ("comfort_index", "Comfort Index (0–100)"),
    ]
    stat_rows = [["Variable", "Count", "Mean", "Std", "Min", "Median", "Max"]]
    for col, lbl in stat_cols:
        s = df_fact[col]
        stat_rows.append([lbl, f"{len(s):,}", f"{s.mean():.2f}", f"{s.std():.2f}", f"{s.min():.2f}", f"{s.median():.2f}", f"{s.max():.2f}"])
    story.append(styled_table(stat_rows, col_widths=[W * 0.28, W * 0.11, W * 0.12, W * 0.11, W * 0.12, W * 0.13, W * 0.13], font_size=7.8, right_align_cols={1, 2, 3, 4, 5, 6}))
    story.append(Spacer(1, 4))
    story.append(Paragraph(
        f"<b>Interpretation:</b> Across all 4,380 city-days, mean daily temperature averages "
        f"{df_fact['temperature_2m_mean'].mean():.1f}°C (median {df_fact['temperature_2m_mean'].median():.1f}°C, "
        f"reaching {df_fact['temperature_2m_max'].max():.1f}°C), while daily precipitation is strongly right-skewed "
        f"(mean {df_fact['precipitation_sum'].mean():.2f} mm vs. median {df_fact['precipitation_sum'].median():.2f} mm, "
        f"max {df_fact['precipitation_sum'].max():.1f} mm) due to intense monsoon downpours. Air quality varies "
        f"dramatically from clean coastal days (min US AQI {df_fact['us_aqi_mean'].min():.1f}) to severe winter smog "
        f"episodes (max PM2.5 {df_fact['pm2_5_mean'].max():.1f} µg/m³, max US AQI {df_fact['us_aqi_mean'].max():.1f}), "
        f"pulling the overall average US AQI to {df_fact['us_aqi_mean'].mean():.1f}.",
        styles["SerifBody"]
    ))

    # ======================= FLOW 4.2 NATURALLY ON PAGE 3 =======================
    story.append(Paragraph("4.2 Extreme heat and Bangladesh divisional monsoon rainfall (RQ1 &amp; RQ2)", styles["SecH2"]))
    story.append(Image(os.path.join(RFIG_DIR, "pair1_heat_rain.png"), width=W, height=W * 0.335))
    story.append(Paragraph("Figure 3. Left: Extreme heat days (>= 35°C) across top cities (RQ1). Right: Annual precipitation across Bangladesh's 8 divisions (RQ2).", styles["FigCap"]))
    story.append(Paragraph(
        f"<b>Interpretation:</b> Extreme heat is heavily concentrated in inland plains. Delhi recorded 98 days "
        f"&gt;= 35°C (peak 43.8°C, diurnal spread 10.55°C), followed by Kolkata (58 days). Inside Bangladesh, western "
        f"inland Rajshahi suffered 50 extreme heat days (peak 42.1°C), closely followed by Dhaka (47) and Khulna (44), "
        f"whereas coastal Chattogram (4) and Barishal (5) benefited from strong Bay of Bengal thermal moderation. "
        f"Conversely, rainfall follows a steep northeast-to-west gradient: Sylhet received 3,919.8 mm (2.65× Rajshahi's "
        f"1,478.6 mm) with 9 heavy-rain days (&gt;= 50 mm/day).",
        styles["SerifBody"]
    ))

    rq2_rows = [["Bangladesh Division", "Annual Precip (mm)", "Monsoon (mm)", "Monsoon Share", "Rainy Days", "Heavy Rain (>=50mm)"]]
    for _, r in rq2.iterrows():
        rq2_rows.append([r["division_city"], f"{r['annual_precip_mm']:,.1f}", f"{r['monsoon_precip_mm']:,.1f}", f"{r['monsoon_share_pct']:.1f}%", str(int(r["rainy_days"])), str(int(r["heavy_rain_days_50mm_plus"]))])
    story.append(styled_table(rq2_rows, col_widths=[W * 0.22, W * 0.17, W * 0.16, W * 0.15, W * 0.14, W * 0.16], font_size=7.7, right_align_cols={1, 2, 3, 4, 5}))
    story.append(Spacer(1, 5))

    rq1_rows = [["City", "Country", "City Group", "Avg Temp (°C)", "Peak (°C)", "Diurnal (°C)", "Days >=35°C"]]
    for _, r in rq1.head(7).iterrows():
        rq1_rows.append([r["city_name"], r["country_name"], r["city_group"], f"{r['avg_temp_c']:.2f}", f"{r['peak_temp_c']:.1f}", f"{r['avg_diurnal_range_c']:.2f}", str(int(r["extreme_heat_days_35c_plus"]))])
    story.append(styled_table(rq1_rows, col_widths=[W * 0.14, W * 0.13, W * 0.25, W * 0.13, W * 0.11, W * 0.12, W * 0.12], font_size=7.6, right_align_cols={3, 4, 5, 6}))
    story.append(Spacer(1, 4))
    story.append(Paragraph(
        f"<b>Interpretation:</b> Across all eight Bangladesh divisions, 60.3% to 70.7% of total annual rainfall falls "
        f"during the four-month Monsoon (June–September). Sylhet (9 heavy-rain days) and Chattogram (6 heavy-rain days) "
        f"account for 60% of Bangladesh's extreme precipitation events, highlighting localized flash-flood exposure.",
        styles["SerifBody"]
    ))

    # ======================= FLOW 4.3 NATURALLY =======================
    story.append(Paragraph("4.3 Air quality benchmarks and seasonal rain washout effect (RQ3 &amp; RQ4)", styles["SecH2"]))
    story.append(Image(os.path.join(RFIG_DIR, "pair2_aqi_washout.png"), width=W, height=W * 0.345))
    story.append(Paragraph("Figure 4. Left: Annual mean US AQI across all 12 cities (RQ4). Right: Dry vs. Rainy day PM2.5 across seasons (RQ3).", styles["FigCap"]))
    story.append(Paragraph(
        f"<b>Interpretation:</b> Cross-source integration reveals a powerful inverse coupling between precipitation and "
        f"particulate pollution. Across every season, rainy days (&gt;= 1 mm) cut urban {code_span('pm2_5_mean')} by "
        f"35% to 52%: in Winter, mean PM2.5 drops 50.0% (from 81.3 µg/m³ on dry days to 40.7 µg/m³ on rainy days, and "
        f"US AQI falls from 161.5 to 102.6); in Post-Monsoon, PM2.5 drops 52.1% (59.3 to 28.4 µg/m³). Geographically, "
        f"Indo-Gangetic plain cities experience chronic unhealthy air, whereas coastal wind dispersion keeps Chattogram "
        f"(AQI 82.8) cleaner than Tokyo (85.5).",
        styles["SerifBody"]
    ))

    rq4_rows = [["Rank", "City", "Country", "Avg PM2.5", "Peak PM2.5", "Avg US AQI", "Unhealthy Days (>150)"]]
    for _, r in rq4.iterrows():
        rq4_rows.append([str(int(r["pollution_rank"])), r["city_name"], r["country_name"], f"{r['annual_avg_pm2_5']:.2f}", f"{r['peak_hourly_pm2_5']:.1f}", f"{r['annual_avg_us_aqi']:.2f}", str(int(r["unhealthy_aqi_days"]))])
    story.append(styled_table(rq4_rows, col_widths=[W * 0.08, W * 0.16, W * 0.15, W * 0.14, W * 0.14, W * 0.14, W * 0.19], font_size=7.6, right_align_cols={0, 3, 4, 5, 6}))
    story.append(Spacer(1, 4))
    story.append(Paragraph(
        f"<b>Interpretation:</b> Delhi (#1, AQI 198.6, 276 unhealthy days) and Rajshahi (#2, AQI 139.0, 193 unhealthy "
        f"days) experience unhealthy air for more than half the year. Five of Bangladesh's eight divisions (Rajshahi, "
        f"Rangpur, Mymensingh, Dhaka, Khulna) exceed 100 unhealthy days annually, while Singapore (AQI 66.1) records zero.",
        styles["SerifBody"]
    ))

    # ======================= FLOW 4.4 NATURALLY =======================
    story.append(Paragraph("4.4 Seasonal pollution cycle, coastal heat stress and livability (RQ5–RQ7)", styles["SecH2"]))
    story.append(Image(os.path.join(RFIG_DIR, "pair3_trends_comfort.png"), width=W, height=W * 0.34))
    story.append(Paragraph("Figure 5. Left: 2025 monthly US AQI trajectory showing winter smog peaks and monsoon washout troughs. Right: Composite Comfort Index (RQ7).", styles["FigCap"]))
    story.append(Paragraph(
        f"<b>Interpretation:</b> Monthly AQI trajectories display a pronounced U-shaped seasonal cycle across South "
        f"Asia: pollution peaks sharply in November–February (exceeding AQI 200–280 in Delhi, Rajshahi, and Dhaka) "
        f"before collapsing during June–September monsoon rains. Balancing moderate temperature, cleaner air, and "
        f"manageable rainfall in RQ7's composite {code_span('comfort_index')}, Singapore (#1, 62.53) and Chattogram "
        f"(#2, 56.17) rank highest overall, while Rajshahi (#11, 32.64) and Delhi (#12, 18.16) rank lowest.",
        styles["SerifBody"]
    ))

    rq5_rows = [["Geography", "Elevation Band", "Cities", "Avg Temp (°C)", "Apparent (°C)", "Heat Delta (°C)", "Humidity (%)", "Max Wind (km/h)"]]
    for _, r in rq5.iterrows():
        hd = f"+{r['avg_heat_stress_delta_c']:.2f}" if r["avg_heat_stress_delta_c"] >= 0 else f"{r['avg_heat_stress_delta_c']:.2f}"
        rq5_rows.append([r["geography_type"], r["elevation_band"], str(int(r["city_count"])), f"{r['avg_temp_c']:.2f}", f"{r['avg_apparent_temp_c']:.2f}", hd, f"{r['avg_humidity_pct']:.1f}%", f"{r['avg_max_wind_kmh']:.1f}"])
    story.append(styled_table(rq5_rows, col_widths=[W * 0.11, W * 0.17, W * 0.08, W * 0.13, W * 0.13, W * 0.13, W * 0.12, W * 0.13], font_size=7.4, right_align_cols={2, 3, 4, 5, 6, 7}))
    story.append(Spacer(1, 4))
    story.append(Paragraph(
        f"<b>Interpretation:</b> Coastal lowland and mid-low cities experience +3.90°C to +5.03°C higher apparent "
        f"temperatures due to 78%–84% relative humidity (RQ5). From RQ6, clear and cloudy winter days push mean AQI "
        f"above 163 under stagnant thermal inversions, whereas rainy days keep mean AQI between 79 and 97 across all seasons.",
        styles["SerifBody"]
    ))

    story.append(Paragraph("4.5 Key analytical takeaways", styles["SecH2"]))
    for b in [
        "<b>Heat vs. Flood Polarization:</b> Western Bangladesh (Rajshahi, Khulna) and Dhaka face severe pre-monsoon heatwaves (44–50 days &gt;= 35°C), while northeastern Sylhet (3,920 mm, 9 heavy-rain days) faces peak monsoon flood risk.",
        "<b>Quantified Rain Washout:</b> Rainfall cuts PM2.5 by 35%–52% in every season, halving Winter PM2.5 from 81.3 to 40.7 µg/m³.",
        "<b>Coastal Livability Advantage:</b> Despite higher humidity stress, coastal wind dispersion and milder heat spikes make Chattogram Bangladesh's cleanest (AQI 82.8) and most livable division (Comfort Index 56.2).",
    ]:
        story.append(Paragraph(f"•  {b}", styles["SerifBullet"]))

    # ======================= PAGE 6: LIMITATIONS, CONCLUSION & REFERENCES =======================
    story.append(PageBreak())
    story.append(Paragraph("5. Limitations and Recommendations", styles["SecH1"]))
    story.append(styled_table([
        ["Limitation", "Recommendation"],
        ["Single calendar year (2025): captures seasonal cycles but not multi-year climate trends.", "Extend NB_00_Raw_Data_Acquisition across 2020–2025 to measure multi-year warming and AQI shifts."],
        ["Gridded API centroids: Open-Meteo ERA5/CAMS represent regional grid cells rather than street sensors.", "Integrate local BMD and DoE ground-station CSVs into LH_Reconciled_Weather for hyper-local calibration."],
        ["Daily AQ aggregation: daily means smooth sharp morning/evening rush-hour pollution spikes.", "Persist hourly partitions in a dedicated Silver table to power peak-hour public health alerts."],
        ["Illustrative Comfort Index weights: temperature, AQI, and rain penalties use fixed weights.", "Calibrate index weights empirically against regional hospital heatstroke and respiratory admission records."],
    ], col_widths=[W * 0.44, W * 0.56], font_size=7.8))

    story.append(Paragraph("6. Conclusion", styles["SecH1"]))
    story.append(Paragraph(
        f"This project delivers a complete, reproducible five-stage data processing pipeline in Microsoft Fabric "
        f"({code_span('PL_Weather_EndToEnd_ETL')}) unifying four real-world meteorological, air quality, geographic, and "
        f"WMO sources across 12 cities and all 365 days of 2025. Every record passed 11/11 automated data quality checks "
        f"in {code_span('LH_Reconciled_Weather')} before being modeled into a Star Schema and three analytical marts in "
        f"{code_span('LH_Analytical_Weather')}. Answering seven SQL research questions revealed that heatwave exposure "
        f"peaks in Rajshahi and Dhaka, monsoon flood risk peaks in Sylhet and Chattogram, precipitation halves winter "
        f"PM2.5 through atmospheric washout, and coastal Chattogram ranks highest in Bangladesh for overall climate–air "
        f"livability. Together, these findings demonstrate the value of integrated multi-source ETL pipelines for urban "
        f"climate and public health planning.",
        styles["SerifBody"]
    ))

    story.append(Paragraph("7. Reproduction and References", styles["SecH1"]))
    story.append(Paragraph(
        f"<b>Microsoft Fabric Workspace:</b> {code_span('Weather Data Processing Project')} containing "
        f"{code_span('PL_Weather_EndToEnd_ETL')}, {code_span('LH_Reconciled_Weather')}, "
        f"{code_span('LH_Analytical_Weather')}, and notebooks {code_span('NB_00_Raw_Data_Acquisition')} through "
        f"{code_span('NB_04_Visualizations_Findings')}. Local mirror: {code_span('README.md')}, "
        f"{code_span('code/01_data_acquisition.py')}–{code_span('code/05_visualizations.py')}, and "
        f"{code_span('code/04_sql_analysis.sql')}.",
        ParagraphStyle("SerifLeft", parent=styles["SerifBody"], alignment=TA_LEFT)
    ))
    refs = [
        ("Open-Meteo Historical Weather Archive API (ERA5, CC BY 4.0):", "https://open-meteo.com/en/docs/historical-weather-api"),
        ("Open-Meteo Air Quality API (CAMS, CC BY 4.0):", "https://open-meteo.com/en/docs/air-quality-api"),
        ("World Bank Countries REST API v2 (Open Data):", "https://api.worldbank.org/v2/country"),
        ("WMO Weather Interpretation Codes (Table 4677):", "https://www.nodc.noaa.gov/archive/arc0021/0002199/1.1/data/0-data/HTML/WMO-CODE/WMO4677.HTM"),
        ("US EPA Air Quality Index (AQI) Basics:", "https://www.airnow.gov/aqi/aqi-basics/"),
    ]
    for lbl, url in refs:
        story.append(Paragraph(
            f'•  <b>{lbl}</b> <a href="{url}" color="#356598"><u>{url}</u></a>',
            styles["SerifBullet"]
        ))

    doc.build(story, onFirstPage=draw_page_number, onLaterPages=draw_page_number)
    print(f"Generated academic-styled PDF report: {PDF_PATH}")


if __name__ == "__main__":
    build_pdf()
