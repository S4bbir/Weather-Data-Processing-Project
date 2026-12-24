"""
04_sql_analysis.py
Executes all 7 SQL research questions from 04_sql_analysis.sql against analytical_weather.db
and saves results to data/analytical/sql_results/.
"""

import os
import re
import sqlite3
import pandas as pd

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ANA_DIR = os.path.join(BASE_DIR, "data", "analytical")
RES_DIR = os.path.join(ANA_DIR, "sql_results")
os.makedirs(RES_DIR, exist_ok=True)

SQL_PATH = os.path.join(BASE_DIR, "code", "04_sql_analysis.sql")
DB_PATH = os.path.join(ANA_DIR, "analytical_weather.db")

with open(SQL_PATH, "r", encoding="utf-8") as f:
    sql_text = f.read()

# Split statements by semicolon
statements = [s.strip() for s in sql_text.split(";") if s.strip() and "SELECT" in s.upper()]

conn = sqlite3.connect(DB_PATH)
for idx, stmt in enumerate(statements, start=1):
    # Extract RQ title from comment if present
    m = re.search(r"--\s*(RQ\d+:[^\n]+)", stmt)
    title = m.group(1).strip() if m else f"RQ{idx}"
    df = pd.read_sql_query(stmt, conn)
    out_csv = os.path.join(RES_DIR, f"rq{idx}_result.csv")
    df.to_csv(out_csv, index=False)
    print(f"\n=== {title} ({len(df)} rows) ===")
    print(df.to_string(index=False))

conn.close()
print(f"\nAll {len(statements)} SQL research question outputs saved to {RES_DIR}")
