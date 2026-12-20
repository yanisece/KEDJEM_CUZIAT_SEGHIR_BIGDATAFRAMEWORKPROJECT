"""Measurements for the report: CSV vs Parquet (size and scan time) with DuckDB, on the bronze results.csv.
The Spark, Trino and DuckDB pipeline times are printed by silver.py, gold.py and verify.py.

    source src/env.sh && python src/benchmark.py
"""

import os
import statistics
import tempfile
import time

import duckdb

BRONZE = f"s3://{os.environ['LAB_BUCKET_NAME']}/{os.environ['BRONZE_PREFIX']}"
QUERY = "SELECT tournament, count(*), avg(home_score::INT - away_score::INT) FROM {} GROUP BY tournament"
RUNS = 5

db = duckdb.connect()
db.execute("INSTALL httpfs; LOAD httpfs")
db.execute("CREATE SECRET (TYPE s3, KEY_ID ?, SECRET ?, SESSION_TOKEN ?, ENDPOINT ?, URL_STYLE 'path', REGION ?)",
           [os.environ["AWS_ACCESS_KEY_ID"], os.environ["AWS_SECRET_ACCESS_KEY"], os.environ["AWS_SESSION_TOKEN"],
            os.environ["AWS_S3_ENDPOINT"], os.environ["AWS_REGION"]])

with tempfile.TemporaryDirectory() as tmp:
    files = {"csv": f"{tmp}/results.csv", "parquet": f"{tmp}/results.parquet"}
    db.execute(f"COPY (FROM read_csv('{BRONZE}/results.csv')) TO '{files['csv']}' (HEADER)")
    db.execute(f"COPY (FROM read_csv('{BRONZE}/results.csv')) TO '{files['parquet']}' "
               "(FORMAT parquet, COMPRESSION zstd)")
    print(f"{'format':8} {'bytes':>10} {'median scan (ms), ' + str(RUNS) + ' runs':>28}")
    for fmt, path in files.items():
        times = []
        for _ in range(RUNS):
            start = time.perf_counter()
            db.execute(QUERY.format(f"'{path}'")).fetchall()
            times.append((time.perf_counter() - start) * 1000)
        print(f"{fmt:8} {os.path.getsize(path):>10} {statistics.median(times):>28.1f}")
