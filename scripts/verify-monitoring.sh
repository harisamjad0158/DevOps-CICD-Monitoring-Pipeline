#!/usr/bin/env bash
set -Eeuo pipefail

cd "$(dirname "$0")/.."

APP_URL="http://127.0.0.1:${APP_PORT:-8081}"
PROM_URL="http://127.0.0.1:${PROMETHEUS_PORT:-9090}"
GRAFANA_URL="http://127.0.0.1:${GRAFANA_PORT:-3000}"

curl -fsS "$PROM_URL/-/ready" >/dev/null

curl -fsS "$GRAFANA_URL/api/health" |
    jq -e '.database == "ok"' >/dev/null

echo "PASS: Prometheus and Grafana healthy"

for INDEX in $(seq 1 20)
do
    curl -fsS "$APP_URL/api/tasks" >/dev/null
    curl -fsS "$APP_URL/api/health" >/dev/null
done

for ATTEMPT in $(seq 1 30)
do
    if curl -fsS "$PROM_URL/api/v1/targets" |
        jq -e 'any(.data.activeTargets[];
            .labels.job == "task-manager" and .health == "up")' \
            >/dev/null &&
        curl -fsSG "$PROM_URL/api/v1/query" \
            --data-urlencode 'query=http_requests_total{job="task-manager"}' |
            jq -e '.data.result | length > 0' >/dev/null
    then
        break
    fi

    if [ "$ATTEMPT" -eq 30 ]; then
        echo "FAIL: Application metrics unavailable"
        exit 1
    fi

    sleep 3
done

echo "PASS: Application scrape target UP"
echo "PASS: Application metrics collected"

curl -fsS "$PROM_URL/api/v1/rules" |
    jq -e '[.data.groups[].rules[]] |
        length == 4 and all(.[]; .health == "ok")' \
        >/dev/null

echo "PASS: Four healthy alert rules loaded"

python3 - <<'PY'
import base64
import json
import os
import urllib.request
from pathlib import Path

config = dict(
    line.split("=", 1)
    for line in Path(".env").read_text().splitlines()
    if "=" in line and not line.startswith("#")
)

user = config["GRAFANA_ADMIN_USER"]
password = config["GRAFANA_ADMIN_PASSWORD"]

token = base64.b64encode(
    f"{user}:{password}".encode()
).decode()

port = os.getenv("GRAFANA_PORT", "3000")


def api(path):
    request = urllib.request.Request(
        f"http://127.0.0.1:{port}{path}",
        headers={"Authorization": f"Basic {token}"},
    )

    with urllib.request.urlopen(request, timeout=15) as response:
        return json.load(response)


source = api("/api/datasources/uid/prometheus")
assert source["url"] == "http://prometheus:9090"

dashboard = api(
    "/api/dashboards/uid/devops-task-manager"
)["dashboard"]

assert len(dashboard["panels"]) == 10

print("PASS: Grafana data source verified")
print("PASS: Grafana dashboard verified")
PY

echo "MONITORING VERIFICATION PASSED"
