"""Tests for application metrics and structured logs."""

import json
import logging

import pytest

from app.main import create_app


@pytest.fixture
def client():
    app = create_app()
    app.config["TESTING"] = True

    return app.test_client()


def read_metrics(client):
    response = client.get("/metrics")

    assert response.status_code == 200

    return response.get_data(as_text=True)


def test_metrics_endpoint_available(client):
    response = client.get("/metrics")

    assert response.status_code == 200


def test_metrics_content_type(client):
    response = client.get("/metrics")

    assert response.content_type.startswith("text/plain")


def test_request_counter_available(client):
    client.get("/unknown")

    assert "http_requests_total" in read_metrics(client)


def test_request_counter_increments(client):
    client.get("/unknown")
    client.get("/unknown")

    metrics = read_metrics(client)

    assert (
        'http_requests_total{method="GET",'
        'route="unmatched",status="404"} 2.0'
        in metrics
    )


def test_request_duration_histogram(client):
    client.get("/unknown")

    metrics = read_metrics(client)

    assert "http_request_duration_seconds_bucket" in metrics
    assert "http_request_duration_seconds_count" in metrics
    assert "http_request_duration_seconds_sum" in metrics


def test_active_requests_return_to_zero(client):
    client.get("/unknown")

    assert (
        "http_requests_in_progress 0.0"
        in read_metrics(client)
    )


def test_process_cpu_metrics(client):
    assert "process_cpu_seconds_total" in read_metrics(client)


def test_process_memory_metrics(client):
    assert "process_resident_memory_bytes" in read_metrics(client)


def test_metrics_scrapes_not_counted(client):
    read_metrics(client)
    read_metrics(client)

    metrics = read_metrics(client)

    assert 'route="/metrics"' not in metrics


def test_unknown_paths_do_not_create_labels(client):
    client.get("/unknown-user-123")
    client.get("/unknown-user-456")

    metrics = read_metrics(client)

    assert "unknown-user-123" not in metrics
    assert "unknown-user-456" not in metrics
    assert 'route="unmatched"' in metrics


def test_dynamic_task_routes_normalized(client):
    client.put("/api/tasks/123", json={})
    client.put("/api/tasks/456", json={})

    metrics = read_metrics(client)

    assert 'route="/api/tasks/<int:task_id>"' in metrics
    assert 'route="/api/tasks/123"' not in metrics
    assert 'route="/api/tasks/456"' not in metrics


def test_structured_request_logging(client, caplog):
    with caplog.at_level(logging.INFO):
        client.get("/unknown?token=private-test-value")

    events = []

    for record in caplog.records:
        try:
            event = json.loads(record.getMessage())
        except (ValueError, TypeError):
            continue

        if event.get("event") == "http_request":
            events.append(event)

    assert events

    event = events[-1]

    assert event["method"] == "GET"
    assert event["route"] == "unmatched"
    assert event["status"] == 404
    assert event["duration_ms"] >= 0
    assert "timestamp" in event
    assert "private-test-value" not in json.dumps(event)
