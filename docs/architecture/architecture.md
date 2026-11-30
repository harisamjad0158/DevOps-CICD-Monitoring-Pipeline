# System Architecture

## CI/CD Pipeline

    Developer
        |
    GitHub Repository
        |
    GitHub Actions CI
        |
    Unit and Integration Tests
        |
    Docker Build and Publication
        |
    GitHub Container Registry
        |
    Automated Staging Deployment
        |
    Application Monitoring

Dependency security scanning runs independently.

## Application Architecture

    Browser
        |
    Nginx Frontend :8081
        |
    Flask Backend :8000
        |
    PostgreSQL :5432

## Monitoring Architecture

    Flask Metrics Endpoint
        |
    Prometheus :9090
        |
    Grafana :3000

Prometheus evaluates four alert rules.
Grafana provides ten dashboard panels.

## Networking

- Frontend network
- Backend network
- Monitoring network

Backend and database ports are not published.
Frontend and monitoring ports bind to localhost.

## Persistent Storage

- PostgreSQL named volume
- Prometheus named volume
- Grafana named volume

## Environment Management

Development runs in Google Cloud Shell.
Automated staging runs on GitHub-hosted runners.
Credentials are stored in an ignored .env file.

## Operational Recovery

Backend failure detection and recovery were tested.
Frontend rollback preserved three database records.
