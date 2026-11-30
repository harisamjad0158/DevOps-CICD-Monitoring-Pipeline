"""Regression tests for the application observability contract."""

from unittest.mock import patch

import pytest

from app.main import create_app


@pytest.fixture
def client():
    app = create_app()
    app.config.update(TESTING=True)

    with app.test_client() as test_client:
        yield test_client


def test_metrics_endpoint_returns_prometheus_format(client):
    """Metrics must remain available in Prometheus text format."""

    response = client.get("/metrics")

    assert response.status_code == 200
    assert response.mimetype == "text/plain"

    body = response.get_data(as_text=True)

    assert "# HELP" in body
    assert "# TYPE" in body
    assert "http_requests_total" in body


def test_metrics_endpoint_without_database_connection(client):
    """Monitoring must remain accessible during database failure."""

    with patch(
        "psycopg.connect",
        side_effect=RuntimeError("Simulated database unavailable"),
    ) as connection:
        response = client.get("/metrics")

    assert response.status_code == 200
    connection.assert_not_called()


def test_metrics_exclude_sensitive_query_parameters(client):
    """Query-string values must not become metric labels."""

    marker = "private-regression-test-marker-987654"

    client.get(
        "/nonexistent-regression-route",
        query_string={"token": marker},
    )

    response = client.get("/metrics")

    assert response.status_code == 200

    body = response.get_data(as_text=True)

    assert marker not in body
    assert 'route="unmatched"' in body
    assert 'status="404"' in body
