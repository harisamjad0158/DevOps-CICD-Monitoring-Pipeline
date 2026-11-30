#!/usr/bin/env bash
set -Eeuo pipefail

cd "$(dirname "$0")/.."

docker compose config --quiet
docker compose build

echo "Docker image build completed successfully."
