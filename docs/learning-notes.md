# Module 05 - DevOps Learning Notes

## DevOps Culture

DevOps combines development and operations through
collaboration, automation and continuous improvement.

Its objectives include reliable releases, shorter
feedback cycles and reproducible infrastructure.

## Git and GitHub

Git tracks source changes and project history.

GitHub provides remote repositories, pull requests,
code review and workflow automation.

A feature branch and pull request were successfully
tested and merged during this project.

## Continuous Integration

CI automatically validates source changes.

The implemented pipeline includes:

- Dependency installation
- Python compilation
- Unit testing
- Docker image builds
- Live integration testing
- Test artifact collection

## Continuous Deployment

Successful main-branch CI triggers the CD workflow.

The CD pipeline:

1. Checks out the verified commit.
2. Builds backend and frontend images.
3. Publishes images to GHCR.
4. Generates staging configuration.
5. Deploys the published images.
6. Executes smoke and integration tests.
7. Verifies monitoring.
8. Collects evidence.
9. Removes temporary staging resources.

## Containerization

Docker packages applications and dependencies.

Docker Compose coordinates the five application
and monitoring services.

Separate networks reduce unnecessary connectivity.

Named volumes preserve persistent data.

## Environment Management

Development and staging use separate configurations.

Credentials are generated and stored outside
version-controlled application source code.

## Monitoring

Prometheus collects numerical application metrics.

The application exposes:

- HTTP request counters
- Request duration histograms
- Active request gauges
- Process CPU metrics
- Process memory metrics
- Process uptime information

## Visualization

Grafana provides ten dashboard panels for
application availability, traffic, errors,
latency, CPU, memory and uptime.

## Alerting

Four Prometheus alert rules monitor:

- Application downtime
- High HTTP error rate
- High request latency
- High process memory

ApplicationDown firing and recovery were tested.

## Logging

Structured application log messages include
HTTP method, normalized route, status and duration.

Container logs support operational troubleshooting.

## Recovery and Rollback

A deliberate backend failure demonstrated
monitoring-based failure detection and recovery.

A separate frontend upgrade and rollback experiment
preserved three PostgreSQL records.

The original frontend was restored exactly.

## Final Learning Outcome

Reliable DevOps requires automated testing,
repeatable deployment, environment management,
monitoring and tested recovery procedures.
