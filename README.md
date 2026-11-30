# DevOps CI/CD & Monitoring Pipeline

A practical DevOps engineering project demonstrating
automated software delivery, containerized deployment,
application monitoring and operational verification.

## Technology Stack

- Git and GitHub
- GitHub Actions
- GitHub Container Registry
- Docker and Docker Compose
- Nginx
- Python Flask and Gunicorn
- PostgreSQL
- Pytest
- Prometheus
- Grafana
- Bash
- pip-audit

## Application Architecture

Browser -> Nginx -> Flask API -> PostgreSQL

Prometheus scrapes application metrics.
Grafana visualizes the collected metrics.
Structured application logs are available through Docker.

## CI/CD Workflows

| Workflow | Responsibility |
|---|---|
| Continuous Integration | Unit tests, Docker builds and integration tests |
| Continuous Deployment | GHCR publication and temporary staging deployment |
| Dependency Security Scan | Python dependency vulnerability scanning |

The deployment workflow runs after successful main-branch CI.

## Local Development

Generate a secure local environment:

    bash scripts/generate-env.sh development

Start the application and monitoring stack:

    bash scripts/start-monitoring.sh development

Verify application health:

    bash scripts/health-check.sh

Verify monitoring:

    bash scripts/verify-monitoring.sh

Stop the stack while preserving volumes:

    bash scripts/stop-monitoring.sh

## Local Endpoints

| Service | Address |
|---|---|
| Application | http://localhost:8081 |
| Prometheus | http://localhost:9090 |
| Grafana | http://localhost:3000 |

## Automated Tests

The application includes 48 unit tests covering
API behavior, input validation, error handling,
Prometheus instrumentation and structured logging.

Live integration tests are included separately.

## Monitoring

The Grafana dashboard contains ten panels covering
availability, request counts, errors, latency,
active requests and process resource consumption.

Four Prometheus alerting rules are configured.

## Security

- Database and Grafana credentials excluded from Git
- Non-root application containers
- Private database networking
- Localhost-bound published ports
- Parameterized SQL queries
- Normalized metric labels
- Restricted application metrics endpoint

## Deployment Scope

The GitHub-hosted staging environment is temporary
and is removed after verification.

The application is intended for educational use.
It is not a public authenticated production service.

## Project Status

Local implementation verified.
Remote CI/CD verification pending.

## Author

Haris Amjad
