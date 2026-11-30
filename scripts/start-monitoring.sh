#!/usr/bin/env bash
set -Eeuo pipefail

cd "$(dirname "$0")/.."

ENVIRONMENT="${1:-development}"

case "$ENVIRONMENT" in
    development|staging)
        ;;
    *)
        echo "Usage: $0 development|staging"
        exit 1
        ;;
esac

test -s .env || {
    echo "Missing .env configuration"
    exit 1
}

export APP_ENV="$ENVIRONMENT"

docker compose \
    -f compose.yaml \
    -f compose.monitoring.yaml \
    config --quiet

docker compose \
    -f compose.yaml \
    -f compose.monitoring.yaml \
    up -d --build --wait --wait-timeout 240

docker compose \
    -f compose.yaml \
    -f compose.monitoring.yaml \
    ps
