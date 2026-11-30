const message = document.getElementById("message");

async function api(path, method = "GET", data) {
    const response = await fetch(path, {
        method,
        headers: {
            "Content-Type": "application/json"
        },
        body: data === undefined
            ? undefined
            : JSON.stringify(data)
    });

    let result;

    try {
        result = await response.json();
    } catch {
        throw new Error(
            `Unexpected server response (${response.status})`
        );
    }

    if (!response.ok) {
        throw new Error(
            result.error || "Request failed"
        );
    }

    return result;
}

async function action(callback) {
    try {
        message.textContent = "";
        await callback();
    } catch (error) {
        message.textContent = error.message;
    }
}

async function loadTasks() {
    const tasks = await api("/api/tasks");
    const container = document.getElementById("tasks");

    container.replaceChildren();

    document.getElementById("total").textContent =
        tasks.length;

    document.getElementById("pending").textContent =
        tasks.filter(task => !task.completed).length;

    document.getElementById("completed").textContent =
        tasks.filter(task => task.completed).length;

    if (tasks.length === 0) {
        const empty = document.createElement("p");

        empty.textContent =
            "No tasks yet. Add your first task.";

        container.append(empty);
        return;
    }

    for (const task of tasks) {
        const row = document.createElement("div");
        row.className = "task";

        const title = document.createElement("span");
        title.textContent = task.title;

        if (task.completed) {
            title.className = "done";
        }

        const toggle = document.createElement("button");

        toggle.textContent =
            task.completed ? "Reopen" : "Complete";

        toggle.onclick = () => action(async () => {
            toggle.disabled = true;

            try {
                await api(`/api/tasks/${task.id}`, "PUT", {
                    completed: !task.completed
                });

                await loadTasks();
            } finally {
                toggle.disabled = false;
            }
        });

        const remove = document.createElement("button");
        remove.textContent = "Delete";

        remove.onclick = () => action(async () => {
            remove.disabled = true;

            try {
                await api(
                    `/api/tasks/${task.id}`,
                    "DELETE"
                );

                await loadTasks();
            } finally {
                remove.disabled = false;
            }
        });

        row.append(title, toggle, remove);
        container.append(row);
    }
}

document.getElementById("task-form").addEventListener(
    "submit",
    event => {
        event.preventDefault();

        action(async () => {
            const input = document.getElementById("title");

            const button = event.currentTarget
                ?.querySelector("button[type='submit']")
                || document.querySelector(
                    "#task-form button[type='submit']"
                );

            const title = input.value.trim();

            if (!title || title.length > 200) {
                throw new Error(
                    "Title must contain 1-200 characters."
                );
            }

            button.disabled = true;

            try {
                await api("/api/tasks", "POST", {
                    title
                });

                input.value = "";

                await loadTasks();
            } finally {
                button.disabled = false;
            }
        });
    }
);

action(loadTasks);
