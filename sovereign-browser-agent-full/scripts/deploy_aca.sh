
#!/usr/bin/env bash
set -euo pipefail

# ====== CONFIG (edit if needed) ======
RG="rg-sovereign-agent"
LOCATION="eastus"
ACR_NAME="acrsovereign$(openssl rand -hex 2)"   # random suffix to avoid name collision
ENV_NAME="env-sovereign"
BACKEND_IMAGE="sovereign/backend:v1"
FRONTEND_IMAGE="sovereign/frontend:v1"
# ====================================

# Login context already exists in Cloud Shell; ensure subscription is selected if needed.
az group create -n "$RG" -l "$LOCATION"

# Create ACR
az acr create -n "$ACR_NAME" -g "$RG" --sku Basic
az acr login -n "$ACR_NAME"

# Build images remotely (no docker engine required)
az acr build -r "$ACR_NAME" -t "$BACKEND_IMAGE" -f backend/Dockerfile .
az acr build -r "$ACR_NAME" -t "$FRONTEND_IMAGE" -f frontend/Dockerfile .

# Enable Container Apps extension/providers (idempotent)
az extension add --name containerapp --upgrade || true
az provider register --namespace Microsoft.App || true
az provider register --namespace Microsoft.OperationalInsights || true

# Create Container Apps environment
az containerapp env create -n "$ENV_NAME" -g "$RG" -l "$LOCATION"

# Deploy backend
BACKEND_REG="${ACR_NAME}.azurecr.io"
az containerapp create   -n sovereign-backend   -g "$RG"   --environment "$ENV_NAME"   --image "$BACKEND_REG/$BACKEND_IMAGE"   --target-port 8080   --ingress external   --registry-server "$BACKEND_REG"   --env-vars HEADLESS=true FRONTEND_ORIGIN="*"

BACKEND_FQDN=$(az containerapp show -n sovereign-backend -g "$RG" --query properties.configuration.ingress.fqdn -o tsv)

echo "Backend FQDN: $BACKEND_FQDN"

# Deploy frontend and point it to backend
az containerapp create   -n sovereign-frontend   -g "$RG"   --environment "$ENV_NAME"   --image "$BACKEND_REG/$FRONTEND_IMAGE"   --target-port 3000   --ingress external   --registry-server "$BACKEND_REG"   --env-vars API_BASE="https://$BACKEND_FQDN"

FRONTEND_FQDN=$(az containerapp show -n sovereign-frontend -g "$RG" --query properties.configuration.ingress.fqdn -o tsv)

echo "
✅ Deployment complete"
echo "Frontend: https://$FRONTEND_FQDN"
echo "Backend : https://$BACKEND_FQDN"
