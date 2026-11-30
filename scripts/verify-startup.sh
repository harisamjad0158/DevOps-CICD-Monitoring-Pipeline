#!/usr/bin/env bash

set -Eeuo pipefail

cd "$(dirname "$0")/.."

docker compose config --quiet

docker compose config --format json |
python3 -c '
import json
import shlex
import sys

config = json.load(sys.stdin)
command = config["services"]["backend"]["command"]

assert command[:2] == ["sh", "-c"], \
    "Unexpected backend shell configuration"

startup = command[2].strip()

assert "\n" not in startup, \
    "Unexpected newline in backend startup command"

assert "initialize_database()" in startup, \
    "Database initialization missing"

assert "&& exec gunicorn" in startup, \
    "Gunicorn startup sequence missing"

gunicorn = startup.split("&& exec ", 1)[1]
arguments = shlex.split(gunicorn)

expected = [
    "gunicorn",
    "--bind", "0.0.0.0:8000",
    "--workers", "1",
    "--threads", "4",
    "app.main:create_app()",
]

assert arguments == expected, \
    f"Unexpected Gunicorn arguments: {arguments}"

print("PASS: Database initialization configured")
print("PASS: Gunicorn startup command valid")
print("PASS: Application factory argument present")
print("PASS: No unexpected shell newline")
print("PASS: Raw Gunicorn access logging disabled")
'
