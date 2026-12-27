#!/usr/bin/env bash
# Deploys wisecow to the current Kubernetes cluster.
# Run from the repository root: bash scripts/deploy.sh <image>

# Stop at the first error
set -euo pipefail

IMAGE="$1"

# 1. Namespace
kubectl apply -f k8s/namespace.yaml

# 2. TLS certificate: create a self-signed one if there is none yet
if [ -z "$(kubectl -n wisecow get secret wisecow-tls --ignore-not-found)" ]; then
    openssl req -x509 -newkey rsa:2048 -nodes -days 365 \
        -subj "/CN=localhost" \
        -addext "subjectAltName=DNS:localhost" \
        -addext "keyUsage=digitalSignature,keyCertSign" \
        -keyout tls.key -out tls.crt
    kubectl -n wisecow create secret tls wisecow-tls --cert=tls.crt --key=tls.key
    rm tls.key
fi

# 3. Application, using the image given on the command line
kubectl apply -f k8s/configmap.yaml -f k8s/service.yaml
sed "s|wisecow:local|$IMAGE|" k8s/deployment.yaml | kubectl apply -f -

# 4. Wait until the new pods are ready
kubectl -n wisecow rollout status deployment/wisecow --timeout=180s
