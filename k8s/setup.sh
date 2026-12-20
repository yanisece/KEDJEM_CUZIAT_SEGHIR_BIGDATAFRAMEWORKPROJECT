#!/usr/bin/env bash
# Deploy, or refresh, Polaris (Iceberg REST catalog) and Trino in the Onyxia namespace.
# Run from the VS Code terminal, at the repository root: bash k8s/setup.sh
# Idempotent. Rerun it after creating a new VS Code service: the Onyxia S3 credentials are STS tokens valid 12 h,
# so polaris-s3 is rewritten with the current ones and the Polaris and Trino pods are restarted to read them.
set -euo pipefail
BUCKET="$KUBERNETES_NAMESPACE"
POLARIS_URI=http://polaris:8181

kubectl create configmap polaris-config \
  --from-literal=POLARIS_CATALOG="$BUCKET" \
  --from-literal=POLARIS_URI="$POLARIS_URI" \
  --from-literal=POLARIS_MGMT_URI=http://polaris-mgmt:8182 \
  --from-literal=POLARIS_REALM=POLARIS \
  --from-literal=POLARIS_CLIENT_ID=root \
  --from-literal=POLARIS_BASE_LOCATION="s3://$BUCKET/warehouse/" \
  --from-literal=S3_ENDPOINT="https://$AWS_S3_ENDPOINT/" \
  --dry-run=client -o yaml | kubectl apply -f -
kubectl create secret generic polaris-s3 \
  --from-literal=AWS_ACCESS_KEY_ID="$AWS_ACCESS_KEY_ID" \
  --from-literal=AWS_SECRET_ACCESS_KEY="$AWS_SECRET_ACCESS_KEY" \
  --from-literal=AWS_SESSION_TOKEN="$AWS_SESSION_TOKEN" \
  --dry-run=client -o yaml | kubectl apply -f -
# Random root secret, created once (the course default s3cr3t is public)
kubectl get secret polaris-credential >/dev/null 2>&1 \
  || kubectl create secret generic polaris-credential --from-literal=POLARIS_ROOT_SECRET="$(openssl rand -hex 16)"

helm repo add --force-update polaris https://downloads.apache.org/polaris/helm-chart
helm repo add --force-update trino https://trinodb.github.io/charts
helm dependency update k8s/polaris
helm upgrade --install polaris k8s/polaris --wait --timeout 10m

# Credential of the dev principal (created by the bootstrap job), stored once for Trino and Spark
if ! kubectl get secret trino-polaris-oauth >/dev/null 2>&1; then
  root_secret="$(kubectl get secret polaris-credential -o jsonpath='{.data.POLARIS_ROOT_SECRET}' | base64 -d)"
  token="$(curl -fsS "$POLARIS_URI/api/catalog/v1/oauth/tokens" -d grant_type=client_credentials \
    -d client_id=root -d client_secret="$root_secret" -d scope=PRINCIPAL_ROLE:ALL | jq -r .access_token)"
  dev="$(curl -fsS -X POST -H "Authorization: Bearer $token" "$POLARIS_URI/api/management/v1/principals/dev/reset" \
    | jq -r '"\(.credentials.clientId):\(.credentials.clientSecret)"')"
  kubectl create secret generic trino-polaris-oauth --from-literal=POLARIS_DEV_CREDENTIAL="$dev"
fi

helm dependency update k8s/trino
helm upgrade --install trino k8s/trino --wait --timeout 10m

# Restart to load the refreshed S3 credentials. Scale to 0 then 1, not `rollout restart`: the quota leaves no room
# for the extra pod of a rolling update.
kubectl scale deployment polaris trino-coordinator --replicas=0
kubectl scale deployment polaris trino-coordinator --replicas=1
for deployment in polaris trino-coordinator; do
  kubectl rollout status deployment "$deployment" --timeout 5m
done
kubectl get pods
