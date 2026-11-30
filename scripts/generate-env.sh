#!/usr/bin/env bash
set -Eeuo pipefail

cd "$(dirname "$0")/.."

ENVIRONMENT="${1:-development}"

case "$ENVIRONMENT" in
    development|staging) ;;
    *)
        echo "Usage: $0 development|staging"
        exit 1
        ;;
esac

if [ -e .env ]; then
    echo "Existing .env preserved."
    exit 0
fi

export TARGET_ENV="$ENVIRONMENT"

umask 077

python3 - <<'PY'
import os
import secrets
from pathlib import Path

config = {
    "POSTGRES_DB": "taskmanager",
    "POSTGRES_USER": "taskuser",
    "POSTGRES_PASSWORD": secrets.token_hex(24),
    "APP_ENV": os.environ["TARGET_ENV"],
    "APP_PORT": "8081",
    "PROMETHEUS_PORT": "9090",
    "GRAFANA_PORT": "3000",
    "GRAFANA_ADMIN_USER": "admin",
    "GRAFANA_ADMIN_PASSWORD": secrets.token_hex(24),
}

if os.getenv("GITHUB_ACTIONS") == "true":
    for key in ("POSTGRES_PASSWORD", "GRAFANA_ADMIN_PASSWORD"):
        print(f"::add-mask::{config[key]}")

with Path(".env").open("x") as file:
    for key, value in config.items():
        file.write(f"{key}={value}\n")

print("Secure environment configuration generated.")
PY

chmod 600 .env
