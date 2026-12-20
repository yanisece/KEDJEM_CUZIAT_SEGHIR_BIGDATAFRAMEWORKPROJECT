"""Independent verification: recompute the gold table with DuckDB, straight from the bronze CSV on S3,
without Spark, Iceberg, Polaris nor Trino, then compare with the Trino gold table. Also checks one figure against
an external source and times DuckDB as the single-engine alternative.

    source src/env.sh && python src/verify.py
"""

import os
import time

import duckdb
import trino

BRONZE = f"s3://{os.environ['LAB_BUCKET_NAME']}/{os.environ['BRONZE_PREFIX']}"
# FIFA World Cup Qatar 2022: 64 matches, 172 goals (record), https://www.fifa.com/en/tournaments/mens/worldcup/qatar2022
WORLD_CUP_2022 = (64, 172)

db = duckdb.connect()
db.execute("INSTALL httpfs; LOAD httpfs")
db.execute("CREATE SECRET (TYPE s3, KEY_ID ?, SECRET ?, SESSION_TOKEN ?, ENDPOINT ?, URL_STYLE 'path', REGION ?)",
           [os.environ["AWS_ACCESS_KEY_ID"], os.environ["AWS_SECRET_ACCESS_KEY"], os.environ["AWS_SESSION_TOKEN"],
            os.environ["AWS_S3_ENDPOINT"], os.environ["AWS_REGION"]])

start = time.time()
duck = db.execute(f"""
    WITH typed AS (
        SELECT TRY_CAST(date AS DATE) AS d, home_team, away_team, TRY_CAST(home_score AS INT) AS hs,
               TRY_CAST(away_score AS INT) AS aw, tournament, city, country, TRY_CAST(neutral AS BOOLEAN) AS neutral
        FROM read_csv('{BRONZE}/results.csv', header = true, all_varchar = true)
    ), clean AS (
        SELECT DISTINCT * FROM typed
        WHERE d IS NOT NULL AND home_team IS NOT NULL AND away_team IS NOT NULL
          AND hs IS NOT NULL AND aw IS NOT NULL AND neutral IS NOT NULL
    ), one_row_per_match AS (
        SELECT * FROM clean QUALIFY count(*) OVER (PARTITION BY d, home_team, away_team) = 1
    ), venue AS (
        SELECT m.*, CASE WHEN neutral THEN 'neutral'
                         WHEN home_team = coalesce(n."current", country) THEN 'home'
                         ELSE 'home_unverified' END AS venue
        FROM one_row_per_match AS m
        LEFT JOIN read_csv('{BRONZE}/former_names.csv', header = true, all_varchar = true) AS n
          ON n.former = m.country
    )
    SELECT year(d) // 10 * 10 AS decade, venue, count(*) AS matches,
           round(avg(CASE WHEN hs > aw THEN 100.0 ELSE 0 END), 2) AS team1_win_pct,
           round(avg(CASE WHEN hs = aw THEN 100.0 ELSE 0 END), 2) AS draw_pct,
           round(avg(CASE WHEN hs < aw THEN 100.0 ELSE 0 END), 2) AS team1_loss_pct
    FROM venue
    WHERE venue IN ('home', 'neutral') AND year(d) >= 1950
    GROUP BY ALL ORDER BY ALL
""").fetchdf()
duck_seconds = time.time() - start

cur = trino.dbapi.connect(host=os.environ["TRINO_HOST"], port=int(os.environ["TRINO_PORT"]),
                          user=os.environ["TRINO_USER"], catalog="lakehouse").cursor()
cur.execute("SELECT decade, venue, matches, team1_win_pct, draw_pct, team1_loss_pct "
            "FROM football_gold.home_advantage_by_decade ORDER BY 1, 2")
gold = {(r[0], r[1]): r[2:] for r in cur.fetchall()}

print(f"{'decade':>6} {'venue':8} {'duckdb (matches, win, draw, loss)':38} trino gold")
differences = 0
for row in duck.itertuples(index=False):
    mine, theirs = (row.matches, row.team1_win_pct, row.draw_pct, row.team1_loss_pct), gold.get((row.decade, row.venue))
    same = theirs is not None and mine[0] == theirs[0] and all(abs(a - b) < 0.011 for a, b in zip(mine[1:], theirs[1:]))
    differences += not same
    print(f"{row.decade:>6} {row.venue:8} {str(mine):38} {theirs}  {'OK' if same else 'DIFFERENT'}")
differences += len(gold) != len(duck)
print(f"rows: duckdb {len(duck)}, trino {len(gold)}; differences: {differences}; duckdb took {duck_seconds:.2f} s")

world_cup = db.execute(f"""
    SELECT count(*), sum(home_score::INT + away_score::INT)
    FROM read_csv('{BRONZE}/results.csv', header = true, all_varchar = true)
    WHERE tournament = 'FIFA World Cup' AND date LIKE '2022-%'
""").fetchone()
print(f"World Cup 2022 in the raw data: {world_cup[0]} matches, {world_cup[1]} goals; FIFA: {WORLD_CUP_2022}")

assert differences == 0, "DuckDB and the Trino gold table disagree"
assert world_cup == WORLD_CUP_2022, "World Cup 2022 does not match the official figures"
print("VERIFICATION PASSED")
