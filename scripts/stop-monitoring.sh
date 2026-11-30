#!/usr/bin/env bash
set -Eeuo pipefail

cd "$(dirname "$0")/.."

docker compose \
    -f compose.yaml \
    -f compose.monitoring.yaml \
    down

echo "Monitoring stack stopped. Volumes preserved."
