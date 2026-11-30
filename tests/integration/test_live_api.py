import json
import subprocess
import urllib.request
import urllib.error
import uuid

BASE_URL = "http://127.0.0.1:8081"

PASS = 0
FAIL = 0
CREATED_IDS = set()

MARKER = f"integration-{uuid.uuid4().hex[:12]}"


def request(path, method="GET", data=None, raw=None):
    body = None

    if data is not None:
        body = json.dumps(data).encode()

    if raw is not None:
        body = raw.encode()

    req = urllib.request.Request(
        BASE_URL + path,
        data=body,
        method=method,
        headers={"Content-Type": "application/json"}
    )

    try:
        response = urllib.request.urlopen(req, timeout=15)
    except urllib.error.HTTPError as error:
        response = error

    with response:
        content = response.read().decode()

        try:
            content = json.loads(content)
        except json.JSONDecodeError:
            pass

        return response.status, content, response.headers


def check(name, condition):
    global PASS, FAIL

    if condition:
        PASS += 1
        print(f"\033[1;32mPASS: {name}\033[0m")
    else:
        FAIL += 1
        print(f"\033[1;31mFAIL: {name}\033[0m")


def database_task(task_id):
    task_id = int(task_id)

    sql = (
        "SELECT row_to_json(t) FROM tasks t "
        f"WHERE id = {task_id};"
    )

    result = subprocess.run(
        [
            "docker", "compose", "exec", "-T", "db",
            "sh", "-c",
            'psql -v ON_ERROR_STOP=1 -At '
            '-U "$POSTGRES_USER" '
            '-d "$POSTGRES_DB" -c "$1"',
            "sh", sql
        ],
        capture_output=True,
        text=True,
        check=True
    )

    output = result.stdout.strip()

    return json.loads(output) if output else None


def create_task(title):
    status, data, _ = request(
        "/api/tasks",
        "POST",
        {"title": title}
    )

    if status == 201 and isinstance(data, dict):
        CREATED_IDS.add(data["id"])

    return status, data


try:
    print("\n===== 01 - APPLICATION CONNECTIVITY =====")

    status, data, headers = request("/api/health")

    check("Health endpoint returns HTTP 200", status == 200)
    check("Application healthy", data["status"] == "healthy")
    check("Database connected", data["database"] == "connected")

    status, data, _ = request("/")

    check("Frontend accessible", status == 200)
    check("Correct application title", "Docker Task Manager" in data)

    status, _, _ = request("/css/style.css")
    check("CSS accessible", status == 200)

    status, _, _ = request("/js/app.js")
    check("JavaScript accessible", status == 200)

    print("\n===== 02 - CREATE AND READ OPERATIONS =====")

    title = f"{MARKER} Docker integration test"

    status, task = create_task(title)

    check("Create task returns HTTP 201", status == 201)

    if status != 201:
        raise RuntimeError("Cannot continue without test task")

    task_id = task["id"]

    check("Task ID generated", isinstance(task_id, int))
    check("Task title correct", task["title"] == title)
    check("New task initially pending", task["completed"] is False)
    check("Creation timestamp exists", bool(task["created_at"]))

    status, tasks, _ = request("/api/tasks")

    check("List tasks returns HTTP 200", status == 200)
    check("Task list is an array", isinstance(tasks, list))
    check(
        "Created task returned by API",
        any(t["id"] == task_id for t in tasks)
    )

    stored = database_task(task_id)

    check("Task exists in PostgreSQL", stored is not None)
    check("Database title matches API", stored["title"] == title)
    check("Database completion state correct", stored["completed"] is False)

    print("\n===== 03 - UPDATE OPERATIONS =====")

    status, task, _ = request(
        f"/api/tasks/{task_id}",
        "PUT",
        {"completed": True}
    )

    check("Complete task returns HTTP 200", status == 200)
    check("Task marked completed", task["completed"] is True)
    check(
        "Completion persisted in PostgreSQL",
        database_task(task_id)["completed"] is True
    )

    status, task, _ = request(
        f"/api/tasks/{task_id}",
        "PUT",
        {"completed": False}
    )

    check("Reopen task returns HTTP 200", status == 200)
    check("Task reopened", task["completed"] is False)
    check(
        "Reopened state persisted",
        database_task(task_id)["completed"] is False
    )

    print("\n===== 04 - INPUT VALIDATION =====")

    for label, value in [
        ("Empty title", ""),
        ("Whitespace title", "   "),
        ("Null title", None),
        ("Numeric title", 123),
        ("Boolean title", True),
        ("Oversized title", "x" * 201),
    ]:
        status, _ = create_task(value)
        check(f"{label} rejected", status == 400)

    status, _, _ = request("/api/tasks", "POST", {})
    check("Missing title rejected", status == 400)

    status, _, _ = request(
        "/api/tasks",
        "POST",
        raw="{invalid"
    )
    check("Malformed JSON rejected", status == 400)

    status, _, _ = request(
        f"/api/tasks/{task_id}",
        "PUT",
        {"completed": "true"}
    )
    check("Invalid completion type rejected", status == 400)

    print("\n===== 05 - SQL PARAMETERIZATION =====")

    special_title = f"{MARKER} Docker's SQL test"

    status, special = create_task(special_title)

    check("Title containing apostrophe accepted", status == 201)

    if status == 201:
        check(
            "Special characters stored correctly",
            database_task(special["id"])["title"] == special_title
        )

    print("\n===== 06 - SECURITY HEADERS =====")

    status, _, headers = request("/api/health")

    check(
        "Content type protection enabled",
        headers.get("X-Content-Type-Options") == "nosniff"
    )

    check(
        "Frame protection enabled",
        headers.get("X-Frame-Options") == "DENY"
    )

    check(
        "API caching disabled",
        headers.get("Cache-Control") == "no-store"
    )

    print("\n===== 07 - DELETE OPERATIONS =====")

    status, data, _ = request(
        f"/api/tasks/{task_id}",
        "DELETE"
    )

    check("Delete task returns HTTP 200", status == 200)
    check("Delete response correct", data["status"] == "deleted")
    check("Task removed from PostgreSQL", database_task(task_id) is None)

    if status == 200:
        CREATED_IDS.discard(task_id)

    status, _, _ = request(
        f"/api/tasks/{task_id}",
        "DELETE"
    )
    check("Repeated deletion returns HTTP 404", status == 404)

    status, _, _ = request(
        f"/api/tasks/{task_id}",
        "PUT",
        {"completed": True}
    )
    check("Missing task update returns HTTP 404", status == 404)

    status, tasks, _ = request("/api/tasks")

    check(
        "Deleted task absent from API",
        all(t["id"] != task_id for t in tasks)
    )

except Exception as error:
    check(f"Unexpected integration error: {error}", False)

finally:
    print("\n===== 08 - TEST DATA CLEANUP =====")

    for task_id in sorted(CREATED_IDS):
        try:
            status, _, _ = request(
                f"/api/tasks/{task_id}",
                "DELETE"
            )

            check(
                f"Temporary task {task_id} cleaned up",
                status in (200, 404)
                and database_task(task_id) is None
            )

        except Exception as error:
            check(f"Cleanup failed for {task_id}: {error}", False)

print("\n===== FINAL INTEGRATION RESULTS =====")
print(f"Passed: {PASS}")
print(f"Failed: {FAIL}")
print(f"Total: {PASS + FAIL}")

if FAIL:
    print("\033[1;31mINTEGRATION TESTING FAILED\033[0m")
    raise SystemExit(1)

print("\033[1;32mALL INTEGRATION TESTS PASSED\033[0m")
print("\033[1;32mSTAGE 3.3 COMPLETED SUCCESSFULLY\033[0m")
