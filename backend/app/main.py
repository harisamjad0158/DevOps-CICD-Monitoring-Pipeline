import os

from flask import Flask, jsonify, request
from .database import get_connection
from .metrics import configure_observability


def create_app():
    app = Flask(__name__)
    app.config["MAX_CONTENT_LENGTH"] = 65536

    @app.get("/api/health")
    def health():
        try:
            with get_connection() as connection:
                connection.execute("SELECT 1")

            return jsonify(
                status="healthy",
                database="connected",
                environment=os.getenv("APP_ENV", "development")
            )
        except Exception:
            app.logger.exception("Database health check failed")
            return jsonify(status="unhealthy"), 503

    @app.get("/api/tasks")
    def list_tasks():
        with get_connection() as connection:
            tasks = connection.execute(
                "SELECT * FROM tasks ORDER BY id DESC LIMIT 100"
            ).fetchall()

        return jsonify(tasks)

    @app.post("/api/tasks")
    def create_task():
        data = request.get_json(silent=True)

        if not isinstance(data, dict):
            return jsonify(error="Invalid JSON"), 400

        title = data.get("title")

        if not isinstance(title, str):
            return jsonify(error="Title is required"), 400

        title = title.strip()

        if not 1 <= len(title) <= 200:
            return jsonify(
                error="Title must contain 1-200 characters"
            ), 400

        with get_connection() as connection:
            task = connection.execute(
                "INSERT INTO tasks (title) VALUES (%s) RETURNING *",
                (title,)
            ).fetchone()

        return jsonify(task), 201

    @app.put("/api/tasks/<int:task_id>")
    def update_task(task_id):
        data = request.get_json(silent=True)

        if not isinstance(data, dict):
            return jsonify(error="Invalid JSON"), 400

        completed = data.get("completed")

        if type(completed) is not bool:
            return jsonify(
                error="Boolean completed field required"
            ), 400

        with get_connection() as connection:
            task = connection.execute(
                """
                UPDATE tasks SET completed = %s
                WHERE id = %s RETURNING *
                """,
                (completed, task_id)
            ).fetchone()

        if task is None:
            return jsonify(error="Task not found"), 404

        return jsonify(task)

    @app.delete("/api/tasks/<int:task_id>")
    def delete_task(task_id):
        with get_connection() as connection:
            task = connection.execute(
                "DELETE FROM tasks WHERE id = %s RETURNING id",
                (task_id,)
            ).fetchone()

        if task is None:
            return jsonify(error="Task not found"), 404

        return jsonify(status="deleted")

    @app.errorhandler(500)
    def internal_error(error):
        return jsonify(error="Internal server error"), 500

    @app.after_request
    def security_headers(response):
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["Cache-Control"] = "no-store"
        return response

    configure_observability(app)

    return app
