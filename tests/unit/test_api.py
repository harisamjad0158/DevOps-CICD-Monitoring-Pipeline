from unittest.mock import MagicMock, patch

import pytest

from app.main import create_app


@pytest.fixture
def client():
    app = create_app()
    app.config["TESTING"] = True
    return app.test_client()


@pytest.fixture
def database():
    with patch("app.main.get_connection") as mock:
        connection = MagicMock()
        mock.return_value.__enter__.return_value = connection
        yield connection


@pytest.fixture
def task():
    return {
        "id": 1,
        "title": "Learn Docker",
        "completed": False
    }


def test_health_success(client, database):
    response = client.get("/api/health")

    assert response.status_code == 200
    assert response.json["status"] == "healthy"
    assert response.json["database"] == "connected"

    database.execute.assert_called_once_with("SELECT 1")


def test_health_database_failure(client):
    with patch(
        "app.main.get_connection",
        side_effect=RuntimeError("Database unavailable")
    ):
        response = client.get("/api/health")

    assert response.status_code == 503
    assert response.json["status"] == "unhealthy"


def test_list_empty_tasks(client, database):
    database.execute.return_value.fetchall.return_value = []

    response = client.get("/api/tasks")

    assert response.status_code == 200
    assert response.json == []


def test_list_existing_tasks(client, database, task):
    database.execute.return_value.fetchall.return_value = [task]

    response = client.get("/api/tasks")

    assert response.status_code == 200
    assert response.json == [task]


def test_create_task(client, database, task):
    database.execute.return_value.fetchone.return_value = task

    response = client.post(
        "/api/tasks",
        json={"title": "Learn Docker"}
    )

    assert response.status_code == 201
    assert response.json == task

    args = database.execute.call_args.args

    assert "%s" in args[0]
    assert args[1] == ("Learn Docker",)


def test_create_task_trims_whitespace(client, database, task):
    database.execute.return_value.fetchone.return_value = task

    response = client.post(
        "/api/tasks",
        json={"title": "  Learn Docker  "}
    )

    assert response.status_code == 201
    assert database.execute.call_args.args[1] == ("Learn Docker",)


@pytest.mark.parametrize(
    "title",
    ["", "   ", None, 123, True, [], {}, "x" * 201]
)
def test_create_invalid_title(client, database, title):
    response = client.post(
        "/api/tasks",
        json={"title": title}
    )

    assert response.status_code == 400
    database.execute.assert_not_called()


def test_create_missing_title(client, database):
    response = client.post("/api/tasks", json={})

    assert response.status_code == 400
    database.execute.assert_not_called()


def test_create_malformed_json(client, database):
    response = client.post(
        "/api/tasks",
        data="{invalid",
        content_type="application/json"
    )

    assert response.status_code == 400
    database.execute.assert_not_called()


def test_create_non_object_json(client, database):
    response = client.post("/api/tasks", json=["Docker"])

    assert response.status_code == 400
    database.execute.assert_not_called()


def test_maximum_title_length(client, database):
    title = "x" * 200

    database.execute.return_value.fetchone.return_value = {
        "id": 1,
        "title": title,
        "completed": False
    }

    response = client.post("/api/tasks", json={"title": title})

    assert response.status_code == 201
    assert response.json["title"] == title


def test_update_completed_task(client, database, task):
    task["completed"] = True

    database.execute.return_value.fetchone.return_value = task

    response = client.put(
        "/api/tasks/1",
        json={"completed": True}
    )

    assert response.status_code == 200
    assert response.json["completed"] is True
    assert database.execute.call_args.args[1] == (True, 1)


def test_reopen_task(client, database, task):
    database.execute.return_value.fetchone.return_value = task

    response = client.put(
        "/api/tasks/1",
        json={"completed": False}
    )

    assert response.status_code == 200
    assert response.json["completed"] is False
    assert database.execute.call_args.args[1] == (False, 1)


@pytest.mark.parametrize(
    "completed",
    ["true", "false", 1, 0, None, [], {}]
)
def test_invalid_completion_value(client, database, completed):
    response = client.put(
        "/api/tasks/1",
        json={"completed": completed}
    )

    assert response.status_code == 400
    database.execute.assert_not_called()


def test_update_missing_completed_field(client, database):
    response = client.put("/api/tasks/1", json={})

    assert response.status_code == 400
    database.execute.assert_not_called()


def test_update_nonexistent_task(client, database):
    database.execute.return_value.fetchone.return_value = None

    response = client.put(
        "/api/tasks/999",
        json={"completed": True}
    )

    assert response.status_code == 404


def test_delete_task(client, database):
    database.execute.return_value.fetchone.return_value = {"id": 1}

    response = client.delete("/api/tasks/1")

    assert response.status_code == 200
    assert response.json["status"] == "deleted"
    assert database.execute.call_args.args[1] == (1,)


def test_delete_nonexistent_task(client, database):
    database.execute.return_value.fetchone.return_value = None

    response = client.delete("/api/tasks/999")

    assert response.status_code == 404


def test_sql_parameterization(client, database):
    title = "Docker's database test"

    database.execute.return_value.fetchone.return_value = {
        "id": 1,
        "title": title,
        "completed": False
    }

    response = client.post("/api/tasks", json={"title": title})

    assert response.status_code == 201

    query, parameters = database.execute.call_args.args

    assert title not in query
    assert "%s" in query
    assert parameters == (title,)


def test_security_headers(client, database):
    response = client.get("/api/health")

    assert response.headers["X-Content-Type-Options"] == "nosniff"
    assert response.headers["X-Frame-Options"] == "DENY"
    assert response.headers["Cache-Control"] == "no-store"


def test_unknown_route(client):
    response = client.get("/api/unknown")

    assert response.status_code == 404


def test_unsupported_method(client):
    response = client.patch("/api/tasks")

    assert response.status_code == 405


def test_internal_server_error():
    app = create_app()
    app.config["TESTING"] = False

    with patch(
        "app.main.get_connection",
        side_effect=RuntimeError("Private database error")
    ):
        response = app.test_client().get("/api/tasks")

    assert response.status_code == 500
    assert "Private database error" not in response.get_data(as_text=True)
