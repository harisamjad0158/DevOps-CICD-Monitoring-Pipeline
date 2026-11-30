# Deployment Guide

## 1. Prerequisites

- Git and GitHub
- Docker Engine
- Docker Compose v2 or compatible
- Python 3.12
- Internet connectivity
- GitHub CLI for workflow inspection

## 2. Clone Repository

    git clone https://github.com/harisamjad0158/DevOps-CICD-Monitoring-Pipeline.git
    cd DevOps-CICD-Monitoring-Pipeline

## 3. Configure Environment

    bash scripts/generate-env.sh development

The script generates database and Grafana credentials.
The .env file is excluded from Git and uses mode 600.

Never publish actual credentials.

## 4. Start Application and Monitoring

    bash scripts/start-monitoring.sh development

The deployment includes five services:

- Nginx frontend
- Flask backend
- PostgreSQL database
- Prometheus
- Grafana

## 5. Service Endpoints

| Service | Local URL |
|---|---|
| Application | http://localhost:8081 |
| Prometheus | http://localhost:9090 |
| Grafana | http://localhost:3000 |

## 6. Verify Application

    bash scripts/health-check.sh
    bash scripts/verify-monitoring.sh

## 7. Local Testing

    python3 -m venv .venv
    .venv/bin/pip install -r backend/requirements.txt
    .venv/bin/pip install -r requirements-dev.txt
    .venv/bin/python -m pytest -q
    .venv/bin/python tests/integration/test_live_api.py

Integration testing requires the running application.

## 8. Google Cloud Shell

Use Web Preview for ports 8081, 9090 and 3000.

For Grafana, configure the current preview hostname
without the HTTPS scheme or trailing slash.

    export GRAFANA_PREVIEW_HOST="YOUR-PREVIEW-HOSTNAME"

    docker compose \
      -f compose.yaml \
      -f compose.monitoring.yaml \
      -f environments/grafana-cloudshell.override.yaml.example \
      up -d --no-deps --force-recreate grafana

Retain this override when recreating Grafana.

Never commit the actual preview hostname.

## 9. Automated CI/CD

GitHub Actions runs automated tests on relevant
push and pull request events.

Successful main-branch CI triggers image publication
and temporary staging deployment.

The dependency security scan runs independently.

## 10. Stop Application

    bash scripts/stop-monitoring.sh

Named volumes are preserved.

Do not remove volumes unless permanent data deletion
is explicitly intended.

## 11. Troubleshooting

    docker compose \
      -f compose.yaml \
      -f compose.monitoring.yaml ps

    docker compose \
      -f compose.yaml \
      -f compose.monitoring.yaml logs --tail=100

Check service health, environment configuration,
network connectivity and monitoring targets.
