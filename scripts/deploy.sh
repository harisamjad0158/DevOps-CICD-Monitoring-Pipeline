#!/usr/bin/env bash
set -Eeuo pipefail

cd "$(dirname "$0")/.."

: "${BACKEND_IMAGE:?BACKEND_IMAGE required}"
: "${FRONTEND_IMAGE:?FRONTEND_IMAGE required}"

test -s .env

DC=(
    docker compose
    -f compose.yaml
    -f compose.monitoring.yaml
    -f compose.staging.yaml
)

"${DC[@]}" config --quiet

"${DC[@]}" pull

"${DC[@]}" up \
    -d \
    --no-build \
    --wait \
    --wait-timeout 240

bash scripts/health-check.sh

"${DC[@]}" ps

echo "Staging deployment completed successfully."
