#!/usr/bin/env bash
# Bronze: download the pinned version of the dataset and upload it unchanged to S3, with a manifest.
# Idempotent: the S3 prefix is keyed by the commit, a rerun overwrites the same keys.
#   source src/env.sh && bash src/ingest.sh
set -euo pipefail

SRC="https://raw.githubusercontent.com/martj42/international_results/$DATASET_SHA"
DST="s3://$LAB_BUCKET_NAME/$BRONZE_PREFIX"
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT

for file in results shootouts former_names; do
  curl -fsSL -o "$TMP/$file.csv" "$SRC/$file.csv"
done

(
  cd "$TMP"
  sha256sum ./*.csv > SHA256SUMS
  cat > manifest.json <<EOF
{"dataset": "International football results from 1872", "source": "https://github.com/martj42/international_results",
 "license": "CC0-1.0", "commit": "$DATASET_SHA", "downloaded_at": "$(date -u +%Y-%m-%dT%H:%M:%SZ)",
 "bytes": $(cat ./*.csv | wc -c)}
EOF
)

aws --endpoint-url "$S3_ENDPOINT_URL" s3 cp --recursive --only-show-errors "$TMP" "$DST/"
aws --endpoint-url "$S3_ENDPOINT_URL" s3 ls --recursive --human-readable --summarize "$DST/"
