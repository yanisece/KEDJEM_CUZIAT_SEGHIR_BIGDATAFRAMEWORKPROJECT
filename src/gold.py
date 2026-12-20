"""Run src/gold.sql on Trino, then print the gold tables and the time of each statement.

    source src/env.sh && python src/gold.py
"""

import os
import time
from pathlib import Path

import pandas as pd
import trino

conn = trino.dbapi.connect(host=os.environ["TRINO_HOST"], port=int(os.environ["TRINO_PORT"]),
                           user=os.environ["TRINO_USER"], catalog="lakehouse", http_scheme="http")


def sql(statement):
    cur = conn.cursor()
    cur.execute(statement)
    rows = cur.fetchall()  # the query only completes when its results are fetched
    return pd.DataFrame(rows, columns=[c[0] for c in cur.description or []])


pd.set_option("display.width", 200)
print(sql("SELECT version() AS trino_version, current_timestamp AS run_at"))
for statement in Path(__file__).with_name("gold.sql").read_text().split(";"):
    body = "\n".join(line for line in statement.splitlines() if not line.startswith("--")).strip()
    if body:
        start = time.time()
        sql(body)
        print(f"{time.time() - start:6.2f} s  {body.splitlines()[0]}")

for table in ("home_advantage_by_decade", "home_advantage_by_match_type", "shootout_first_shooter"):
    print(f"--- football_gold.{table}")
    print(sql(f"SELECT * FROM football_gold.{table} ORDER BY 1, 2" if table != "shootout_first_shooter"
              else f"SELECT * FROM football_gold.{table}").to_string(index=False))
