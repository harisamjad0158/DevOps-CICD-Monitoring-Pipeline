#!/usr/bin/env bash
set -Eeuo pipefail

cd "$(dirname "$0")/.."

if [ "$#" -ne 2 ]; then
    echo "Usage: $0 PREVIOUS_BACKEND_IMAGE PREVIOUS_FRONTEND_IMAGE"
    exit 1
fi

export BACKEND_IMAGE="$1"
export FRONTEND_IMAGE="$2"

echo "Deploying selected previous application version."

bash scripts/deploy.sh

echo "Rollback deployment health check passed."
