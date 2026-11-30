"""Application metrics and structured request logging."""

import json
import logging
import time
from datetime import datetime, timezone

from flask import Response, g, request

from prometheus_client import (
    CollectorRegistry,
    Counter,
    Gauge,
    Histogram,
    ProcessCollector,
    PlatformCollector,
    CONTENT_TYPE_LATEST,
    generate_latest,
)


def configure_observability(app):
    """Register isolated metrics and request hooks."""

    registry = CollectorRegistry()

    ProcessCollector(registry=registry)
    PlatformCollector(registry=registry)

    requests_total = Counter(
        "http_requests_total",
        "Total application HTTP requests",
        ["method", "route", "status"],
        registry=registry,
    )

    request_duration = Histogram(
        "http_request_duration_seconds",
        "Application HTTP request duration",
        ["method", "route"],
        buckets=(
            0.005, 0.01, 0.025, 0.05,
            0.1, 0.25, 0.5, 1, 2.5, 5, 10
        ),
        registry=registry,
    )

    requests_in_progress = Gauge(
        "http_requests_in_progress",
        "Current active application requests",
        registry=registry,
    )

    app.extensions["prometheus_registry"] = registry
    app.logger.setLevel(logging.INFO)

    def normalized_route():
        if request.url_rule is None:
            return "unmatched"

        return request.url_rule.rule

    @app.before_request
    def begin_request():
        if request.path == "/metrics":
            return

        g.metrics_started = time.perf_counter()
        g.metrics_active = True

        requests_in_progress.inc()

    @app.after_request
    def record_request(response):
        started = getattr(g, "metrics_started", None)

        if started is None:
            return response

        duration = time.perf_counter() - started
        route = normalized_route()

        method = request.method

        if method not in {
            "GET", "POST", "PUT", "DELETE",
            "PATCH", "HEAD", "OPTIONS"
        }:
            method = "OTHER"

        requests_total.labels(
            method=method,
            route=route,
            status=str(response.status_code),
        ).inc()

        request_duration.labels(
            method=method,
            route=route,
        ).observe(duration)

        event = {
            "timestamp": datetime.now(
                timezone.utc
            ).isoformat(),
            "event": "http_request",
            "method": method,
            "route": route,
            "status": response.status_code,
            "duration_ms": round(duration * 1000, 3),
        }

        app.logger.info(json.dumps(event))

        return response

    @app.teardown_request
    def finish_request(exception=None):
        if getattr(g, "metrics_active", False):
            requests_in_progress.dec()
            g.metrics_active = False

    @app.get("/metrics")
    def prometheus_metrics():
        return Response(
            generate_latest(registry),
            content_type=CONTENT_TYPE_LATEST,
        )
