# Environment shared by every step. Source it in the VS Code (Onyxia) terminal, from the repository root:
#   source src/env.sh
# Onyxia already sets AWS_ACCESS_KEY_ID, AWS_SECRET_ACCESS_KEY, AWS_SESSION_TOKEN, AWS_S3_ENDPOINT and
# KUBERNETES_NAMESPACE in the service.

export LAB_BUCKET_NAME="$KUBERNETES_NAMESPACE"
export AWS_REGION=us-east-1
export S3_ENDPOINT_URL="https://$AWS_S3_ENDPOINT"

# Pinned version of the dataset (commit of github.com/martj42/international_results, 2026-11-23)
export DATASET_SHA=ca84241bb3eed854a1956a2fab442fe4daad40dd
export BRONZE_PREFIX="project/bronze/international_results/$DATASET_SHA"

export POLARIS_URI=http://polaris:8181
export POLARIS_CATALOG="$LAB_BUCKET_NAME"
POLARIS_DEV_CREDENTIAL="$(kubectl get secret trino-polaris-oauth -o jsonpath='{.data.POLARIS_DEV_CREDENTIAL}' | base64 -d)"
export POLARIS_DEV_CREDENTIAL

export TRINO_HOST=trino TRINO_PORT=8080 TRINO_USER="$KUBERNETES_NAMESPACE"
export ICEBERG_PACKAGE=org.apache.iceberg:iceberg-spark-runtime-4.1_2.13:1.11.0
