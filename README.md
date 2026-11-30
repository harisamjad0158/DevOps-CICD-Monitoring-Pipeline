# DevOps CI/CD Monitoring Pipeline

An automated DevOps project demonstrating CI/CD,
containerization, monitoring and operational recovery.

## Technology Stack

| Component | Technology |
|---|---|
| Source Control | Git and GitHub |
| CI/CD | GitHub Actions |
| Registry | GitHub Container Registry |
| Containers | Docker and Docker Compose |
| Frontend | Nginx, HTML, CSS, JavaScript |
| Backend | Flask and Gunicorn |
| Database | PostgreSQL |
| Monitoring | Prometheus |
| Visualization | Grafana |
| Testing | Pytest and API integration tests |
| Security | pip-audit |
| Environment | Google Cloud Shell |

## Pipeline Architecture

Developer -> GitHub -> CI -> Test -> Docker Build
-> GHCR -> Staging Deployment -> Monitoring

## Verified Results

| Verification | Result |
|---|---|
| Unit tests | 51/51 passed |
| Integration checks | 45/45 passed |
| GitHub workflows | 3/3 passed |
| Docker images | 2/2 verified |
| Grafana panels | 10/10 |
| Prometheus rules | 4/4 loaded |
| Rollback records | 3/3 preserved |
| Final acceptance | PASS |

## Quick Start

    git clone https://github.com/harisamjad0158/DevOps-CICD-Monitoring-Pipeline.git
    cd DevOps-CICD-Monitoring-Pipeline
    bash scripts/generate-env.sh development
    bash scripts/start-monitoring.sh development

## Service Endpoints

| Service | Address |
|---|---|
| Application | http://localhost:8081 |
| Prometheus | http://localhost:9090 |
| Grafana | http://localhost:3000 |

## Verification

    bash scripts/health-check.sh
    bash scripts/verify-monitoring.sh

## Project Scope

Production-oriented DevOps practices implemented
in a controlled learning environment.

Automated deployment targets temporary staging
infrastructure on GitHub-hosted runners.

## Project Documentation

- [System Architecture](docs/architecture/architecture.md)
- [Deployment Guide](docs/deployment-guide.md)
- [Learning Notes](docs/learning-notes.md)
- [Final Verification Report](docs/reports/final-verification.md)
- [Known Limitations](docs/limitations.md)

## Verified Implementation

Implementation commit: `583c6cf7bb6ce38927cd9317b4de192f776387b4`

- [CI workflow](https://github.com/harisamjad0158/DevOps-CICD-Monitoring-Pipeline/actions/runs/46531816278): PASS
- [SECURITY workflow](https://github.com/harisamjad0158/DevOps-CICD-Monitoring-Pipeline/actions/runs/46531816312): PASS
- [CD workflow](https://github.com/harisamjad0158/DevOps-CICD-Monitoring-Pipeline/actions/runs/46532012919): PASS
