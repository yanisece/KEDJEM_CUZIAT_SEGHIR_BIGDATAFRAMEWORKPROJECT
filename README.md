# Home advantage in international football (Big Data Framework, ECE Fall 2026)

## Authors

KEDJEM Yanis · CUZIAT Martin · SEGHIR Illan

## Prerequisites

- Onyxia VS Code PySpark service (Spark 4.1.1, Python 3.13), Kubernetes role `admin` (for `helm`), memory limit
  2000Mi: Polaris, PostgreSQL and Trino use the rest of the 4 GiB quota.
- `aws`, `kubectl`, `helm`, `jq`, `spark-submit` (in the image) and `pip install -r src/requirements.txt`.

## Dataset

| | |
|---|---|
| Name | International football results from 1872 (Mart Jürisoo) |
| URL | <https://github.com/martj42/international_results>, pinned commit `ca84241bb3eed854a1956a2fab442fe4daad40dd` |
| License | CC0-1.0 (public domain) |
| Download date | 2026-12-16 |
| Size | 3.8 MB: `results.csv` 3,776,581 B (50,093 matches), `shootouts.csv` 30,989 B, `former_names.csv` 1,691 B |

## Problem statement

Does playing at home still give an advantage in men's international football? For each decade since 1950, we compare
the net result (win % − loss %) of the home team with that of the first-listed team on neutral ground, the control
group. Secondary question: does the team that shoots first win penalty shootouts more often?

## S3 paths

Bucket = the Onyxia namespace of whoever runs the pipeline (ours: `user-i-seghir-ece`).

| Layer | Path | Content |
|---|---|---|
| Raw (bronze) | `s3://<bucket>/project/bronze/international_results/<commit>/` | the 3 CSV unchanged, `manifest.json`, `SHA256SUMS` |
| Silver | `s3://<bucket>/warehouse/football_silver/{matches,shootouts,rejected}/` | Iceberg tables, Polaris catalog `<bucket>` |
| Gold | `s3://<bucket>/warehouse/football_gold/<table>-<uuid>/` | Iceberg tables written by Trino |

## Reproduction

In the VS Code terminal:

```bash
git clone https://github.com/yanisece/KEDJEM_CUZIAT_SEGHIR_BIGDATAFRAMEWORKPROJECT.git && cd KEDJEM_CUZIAT_SEGHIR_BIGDATAFRAMEWORKPROJECT
pip install -r src/requirements.txt
bash k8s/setup.sh                                  # 1. deploy or refresh Polaris and Trino (~5 min)
source src/env.sh                                  # 2. variables of every step
bash src/ingest.sh                                 # 3. raw data -> S3 bronze
spark-submit --packages $ICEBERG_PACKAGE src/silver.py   # 4. bronze -> silver Iceberg tables + quality report
python src/gold.py                                 # 5. silver -> gold tables with Trino
python src/verify.py                               # 6. independent check with DuckDB on the raw CSV
python src/benchmark.py                            # 7. CSV vs Parquet measurements
```

Restart: rerun the failed step, then the next ones. Every step is idempotent (fixed S3 keys, `createOrReplace`,
`DROP` + `CREATE` in gold). In a new VS Code service (S3 credentials expire after 12 h), run `bash k8s/setup.sh` and
`source src/env.sh` first. Cleanup: `helm uninstall trino polaris` and
`aws --endpoint-url $S3_ENDPOINT_URL s3 rm --recursive s3://$LAB_BUCKET_NAME/project/`.

Evidence (S3 contents, one trace per component, namespace, date and time): [`evidence/`](evidence/).
