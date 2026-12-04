#!/usr/bin/env bash
# Deploy (or redeploy) the EnsembleLP wallet demo to Azure Container Apps.
# Requires: az CLI logged in (`az login`) with rights to create resources in the target subscription.
# No credentials are read or stored by this script; ACR build and image pull use your az session / managed identity.
set -euo pipefail

RG="${RG:-rg-ensemblelp-demo}"
LOCATION="${LOCATION:-centralindia}"
HERE="$(cd "$(dirname "$0")" && pwd)"
ROOT="$(cd "$HERE/../.." && pwd)"

if ! git -C "$ROOT" diff --quiet HEAD --; then
  echo "Release checkout has staged or modified files. The deployment builds a committed revision." >&2
  exit 1
fi
REVISION="$(git -C "$ROOT" rev-parse HEAD)"
TAG="${TAG:-${REVISION:0:12}}"
CONTEXT="$(mktemp -d)"
trap 'rm -rf "$CONTEXT"' EXIT
git -C "$ROOT" archive "$REVISION" | tar -x -C "$CONTEXT"

echo "Subscription: $(az account show --query '{name:name,id:id}' -o tsv)"
az provider register --namespace Microsoft.App --wait >/dev/null
az provider register --namespace Microsoft.ContainerRegistry --wait >/dev/null

az group create -n "$RG" -l "$LOCATION" \
  --tags project=ensemblelp hookathon=HK-UHI11-1317 scope=wallet-demo -o none

# Phase 1: registry + identity (+ AcrPull). Idempotent.
az deployment group create -g "$RG" -n ensemblelp-registry \
  -f "$CONTEXT/infra/azure/main.bicep" -p location="$LOCATION" deployApp=false -o none
ACR="$(az deployment group show -g "$RG" -n ensemblelp-registry --query properties.outputs.registryName.value -o tsv)"

# Phase 2: build the image in ACR (no local docker needed), tagged with the git sha.
az acr build --build-arg "SOURCE_REVISION=$REVISION" -r "$ACR" -t "ensemblelp-demo:$TAG" -t ensemblelp-demo:latest "$CONTEXT"

# Phase 3: environment + container app pointing at the new tag.
az deployment group create -g "$RG" -n ensemblelp-app \
  -f "$CONTEXT/infra/azure/main.bicep" -p location="$LOCATION" deployApp=true imageTag="$TAG" -o none
FQDN="$(az deployment group show -g "$RG" -n ensemblelp-app --query properties.outputs.appFqdn.value -o tsv)"
python3 "$CONTEXT/infra/azure/smoke.py" "https://$FQDN" "$REVISION"
echo "Live: https://$FQDN"
