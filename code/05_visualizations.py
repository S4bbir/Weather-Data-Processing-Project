"""
05_visualizations.py
BDS2203 - Data Processing Course Project
Generates 6 publication-quality visualizations for the Report and Presentation.
"""

import os
import sqlite3
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.ticker as mtick
import seaborn as sns

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ANA_DIR = os.path.join(BASE_DIR, "data", "analytical")
RES_DIR = os.path.join(ANA_DIR, "sql_results")
CHART_DIR = os.path.join(BASE_DIR, "charts")
os.makedirs(CHART_DIR, exist_ok=True)

sns.set_theme(style="whitegrid", context="notebook", font_scale=1.05)
PALETTE_GROUP = {"Bangladesh": "#0F766E", "Regional/Global Benchmark": "#D97706"}

conn = sqlite3.connect(os.path.join(ANA_DIR, "analytical_weather.db"))
df_monthly = pd.read_sql("SELECT * FROM agg_monthly_city_summary", conn)
df_fact = pd.read_sql("SELECT * FROM fact_daily_weather_aqi", conn)
df_city = pd.read_sql("SELECT * FROM dim_city", conn)
conn.close()

rq1 = pd.read_csv(os.path.join(RES_DIR, "rq1_result.csv"))
rq2 = pd.read_csv(os.path.join(RES_DIR, "rq2_result.csv"))
rq3 = pd.read_csv(os.path.join(RES_DIR, "rq3_result.csv"))
rq4 = pd.read_csv(os.path.join(RES_DIR, "rq4_result.csv"))
rq7 = pd.read_csv(os.path.join(RES_DIR, "rq7_result.csv"))

# -------------------------------------------------------------------------
# FIG 1: Extreme Heat Days (>=35 C) & Peak Temperature by City (RQ1)
# -------------------------------------------------------------------------
fig, ax1 = plt.subplots(figsize=(9.5, 5.0), dpi=220)
rq1_s = rq1.sort_values("extreme_heat_days_35c_plus", ascending=True)
colors = [PALETTE_GROUP[g] for g in rq1_s["city_group"]]
bars = ax1.barh(rq1_s["city_name"], rq1_s["extreme_heat_days_35c_plus"], color=colors, edgecolor="white", height=0.68)
ax1.set_xlabel("Number of Extreme Heat Days (Max Temp >= 35°C)", fontweight="bold")
ax1.set_title("2025 Extreme Heat Days (>= 35°C) & Peak Temperatures Across 12 Cities", fontweight="bold", pad=12)
for bar, peak in zip(bars, rq1_s["peak_temp_c"]):
    w = bar.get_width()
    ax1.text(w + 1.5, bar.get_y() + bar.get_height()/2, f"{int(w)}d (Peak {peak:.1f}°C)", va="center", fontsize=8.8, color="#1F2937")
ax1.set_xlim(0, rq1_s["extreme_heat_days_35c_plus"].max() + 26)
from matplotlib.patches import Patch
ax1.legend(handles=[Patch(facecolor=v, label=k) for k, v in PALETTE_GROUP.items()], loc="lower right", frameon=True)
plt.tight_layout()
plt.savefig(os.path.join(CHART_DIR, "fig1_extreme_heat_by_city.png"))
plt.close()

# -------------------------------------------------------------------------
# FIG 2: Bangladesh Divisional Annual vs. Monsoon Rainfall & Heavy Rain Days (RQ2)
# -------------------------------------------------------------------------
fig, ax1 = plt.subplots(figsize=(9.2, 4.8), dpi=220)
x = np.arange(len(rq2))
non_monsoon = rq2["annual_precip_mm"] - rq2["monsoon_precip_mm"]
ax1.bar(x, rq2["monsoon_precip_mm"], width=0.58, label="Monsoon (Jun–Sep)", color="#0284C7")
ax1.bar(x, non_monsoon, bottom=rq2["monsoon_precip_mm"], width=0.58, label="Non-Monsoon", color="#93C5FD")
ax1.set_xticks(x)
ax1.set_xticklabels(rq2["division_city"], rotation=20, ha="right")
ax1.set_ylabel("Total Precipitation (mm)", fontweight="bold", color="#0369A1")
ax1.set_title("Bangladesh 8 Divisions: Annual vs. Monsoon Rainfall & Heavy Rain Days (>=50mm)", fontweight="bold", pad=12)

ax2 = ax1.twinx()
ax2.plot(x, rq2["heavy_rain_days_50mm_plus"], color="#DC2626", marker="o", linewidth=2.2, markersize=7, label="Heavy Rain Days (>=50mm)")
ax2.set_ylabel("Heavy Rain Days (>=50mm/day)", fontweight="bold", color="#DC2626")
ax2.grid(False)
ax2.set_ylim(0, rq2["heavy_rain_days_50mm_plus"].max() + 3)

for xi, tot, pct in zip(x, rq2["annual_precip_mm"], rq2["monsoon_share_pct"]):
    ax1.text(xi, tot + 60, f"{int(tot)}mm\n({pct:.0f}%)", ha="center", va="bottom", fontsize=8, color="#1E3A8A")

lines1, labels1 = ax1.get_legend_handles_labels()
lines2, labels2 = ax2.get_legend_handles_labels()
ax1.legend(lines1 + lines2, labels1 + labels2, loc="upper right", frameon=True)
plt.tight_layout()
plt.savefig(os.path.join(CHART_DIR, "fig2_bd_monsoon_rainfall.png"))
plt.close()

# -------------------------------------------------------------------------
# FIG 3: Rain Washout Effect on PM2.5 & US AQI by Season (RQ3)
# -------------------------------------------------------------------------
season_order = ["Winter", "Pre-Monsoon", "Monsoon", "Post-Monsoon"]
rq3["season"] = pd.Categorical(rq3["season"], categories=season_order, ordered=True)
rq3 = rq3.sort_values(["season", "rain_status"])

fig, axes = plt.subplots(1, 2, figsize=(10.5, 4.5), dpi=220)
sns.barplot(data=rq3, x="season", y="avg_pm2_5", hue="rain_status", palette=["#EF4444", "#0EA5E9"], ax=axes[0])
axes[0].set_title("Mean PM2.5 (µg/m³): Dry vs. Rainy Days", fontweight="bold")
axes[0].set_xlabel("")
axes[0].set_ylabel("Mean PM2.5 (µg/m³)", fontweight="bold")
axes[0].legend(title="", loc="upper right")
for container in axes[0].containers:
    axes[0].bar_label(container, fmt="%.1f", fontsize=8.5, padding=2)

sns.barplot(data=rq3, x="season", y="avg_us_aqi", hue="rain_status", palette=["#F97316", "#14B8A6"], ax=axes[1])
axes[1].set_title("Mean US AQI: Dry vs. Rainy Days", fontweight="bold")
axes[1].set_xlabel("")
axes[1].set_ylabel("Mean US AQI", fontweight="bold")
axes[1].legend(title="", loc="upper right")
for container in axes[1].containers:
    axes[1].bar_label(container, fmt="%.0f", fontsize=8.5, padding=2)

fig.suptitle("Precipitation Washout Effect: Rainfall Cuts PM2.5 by 35%–52% Across All Seasons", fontweight="bold", y=1.02)
plt.tight_layout()
plt.savefig(os.path.join(CHART_DIR, "fig3_rain_washout_aqi.png"), bbox_inches="tight")
plt.close()

# -------------------------------------------------------------------------
# FIG 4: Air Quality Comparison — Bangladesh vs. Regional/Global Benchmarks (RQ4)
# -------------------------------------------------------------------------
fig, ax = plt.subplots(figsize=(9.5, 5.0), dpi=220)
rq4_s = rq4.sort_values("annual_avg_us_aqi", ascending=True)
colors = [PALETTE_GROUP[g] for g in rq4_s["city_group"]]
bars = ax.barh(rq4_s["city_name"], rq4_s["annual_avg_us_aqi"], color=colors, height=0.68)
ax.axvline(100, color="#F59E0B", linestyle="--", linewidth=1.3, label="Moderate/USG Threshold (AQI 100)")
ax.axvline(150, color="#DC2626", linestyle="--", linewidth=1.3, label="Unhealthy Threshold (AQI 150)")
for bar, pm, unhd in zip(bars, rq4_s["annual_avg_pm2_5"], rq4_s["unhealthy_aqi_days"]):
    w = bar.get_width()
    ax.text(w + 2.5, bar.get_y() + bar.get_height()/2, f"AQI {w:.1f} | PM2.5 {pm:.1f} | {int(unhd)} unhlthy d", va="center", fontsize=8.2)
ax.set_xlim(0, rq4_s["annual_avg_us_aqi"].max() + 92)
ax.set_xlabel("Annual Mean US AQI (2025)", fontweight="bold")
ax.set_title("Air Quality Benchmark: Bangladesh Divisions vs. Regional/Global Cities", fontweight="bold", pad=12)
handles = [Patch(facecolor=v, label=k) for k, v in PALETTE_GROUP.items()]
l_handles, l_labels = ax.get_legend_handles_labels()
ax.legend(handles=handles + l_handles, loc="lower right", fontsize=8.5, frameon=True)
plt.tight_layout()
plt.savefig(os.path.join(CHART_DIR, "fig4_aqi_benchmark.png"))
plt.close()

# -------------------------------------------------------------------------
# FIG 5: Monthly Temperature & AQI Trajectory (Dhaka vs. Rajshahi vs. Chattogram vs. Singapore vs. Delhi)
# -------------------------------------------------------------------------
sel_cities = ["Dhaka", "Rajshahi", "Chattogram", "Delhi", "Singapore"]
df_m_sel = df_monthly[df_monthly["city_name"].isin(sel_cities)].sort_values("month_num")
fig, axes = plt.subplots(1, 2, figsize=(11.0, 4.5), dpi=220)
city_colors = {"Dhaka": "#0F766E", "Rajshahi": "#DC2626", "Chattogram": "#0284C7", "Delhi": "#7C3AED", "Singapore": "#16A34A"}

for city in sel_cities:
    sub = df_m_sel[df_m_sel["city_name"] == city]
    axes[0].plot(sub["month_num"], sub["avg_temp_c"], marker="o", linewidth=2.0, label=city, color=city_colors[city])
    axes[1].plot(sub["month_num"], sub["avg_us_aqi"], marker="s", linewidth=2.0, label=city, color=city_colors[city])

months_lbl = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
for ax in axes:
    ax.set_xticks(range(1, 13))
    ax.set_xticklabels(months_lbl, fontsize=8.5)
    ax.legend(frameon=True, fontsize=8.5)

axes[0].set_title("Monthly Mean Temperature (°C)", fontweight="bold")
axes[0].set_ylabel("Temperature (°C)", fontweight="bold")
axes[1].set_title("Monthly Mean US AQI (Seasonal Pollution Cycle)", fontweight="bold")
axes[1].set_ylabel("Mean US AQI", fontweight="bold")
fig.suptitle("2025 Seasonal Climate & Air Pollution Trajectories Across Key Cities", fontweight="bold", y=1.02)
plt.tight_layout()
plt.savefig(os.path.join(CHART_DIR, "fig5_monthly_temp_aqi_trends.png"), bbox_inches="tight")
plt.close()

# -------------------------------------------------------------------------
# FIG 6: Composite Climate-Air Comfort Index Ranking (RQ7)
# -------------------------------------------------------------------------
fig, ax = plt.subplots(figsize=(9.5, 4.8), dpi=220)
rq7_s = rq7.sort_values("annual_comfort_index", ascending=True)
colors = [PALETTE_GROUP[g] for g in rq7_s["city_group"]]
bars = ax.barh(rq7_s["city_name"], rq7_s["annual_comfort_index"], color=colors, height=0.68)
for bar, w_c, m_c in zip(bars, rq7_s["winter_comfort"], rq7_s["monsoon_comfort"]):
    w = bar.get_width()
    ax.text(w + 0.8, bar.get_y() + bar.get_height()/2, f"{w:.1f}  (Win: {w_c:.1f} | Mon: {m_c:.1f})", va="center", fontsize=8.4)
ax.set_xlim(0, rq7_s["annual_comfort_index"].max() + 24)
ax.set_xlabel("Composite Climate–Air Comfort Index (0–100, Higher = Better)", fontweight="bold")
ax.set_title("2025 Composite Climate–Air Comfort Index Across All 12 Cities", fontweight="bold", pad=12)
ax.legend(handles=[Patch(facecolor=v, label=k) for k, v in PALETTE_GROUP.items()], loc="lower right", frameon=True)
plt.tight_layout()
plt.savefig(os.path.join(CHART_DIR, "fig6_comfort_index_ranking.png"))
plt.close()

print("Generated 6 charts in:", CHART_DIR)
for fn in sorted(os.listdir(CHART_DIR)):
    print(" ", fn)
