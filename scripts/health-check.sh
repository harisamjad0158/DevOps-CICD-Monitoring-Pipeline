#!/usr/bin/env bash
set -Eeuo pipefail

cd "$(dirname "$0")/.."

PORT="${APP_PORT:-8081}"
BASE_URL="http://127.0.0.1:${PORT}"

for ATTEMPT in $(seq 1 30)
do
    if curl -fsS --max-time 5 \
        "$BASE_URL/api/health" |
        jq -e \
        '.status == "healthy" and .database == "connected"' \
        >/dev/null
    then
        curl -fsS "$BASE_URL/" >/dev/null

        echo "PASS: Application frontend available"
        echo "PASS: Application API healthy"
        echo "PASS: Database connected"

        exit 0
    fi

    sleep 3
done

echo "FAIL: Application health check timed out"
exit 1
