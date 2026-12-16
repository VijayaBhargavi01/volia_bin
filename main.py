from flask import Flask, request, redirect, url_for, render_template_string
import sqlite3

app = Flask(__name__)

DB_NAME = "tasks.db"


# Database connection
def get_db():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn


# Create database table
def init_db():
    conn = get_db()

    conn.execute("""
        CREATE TABLE IF NOT EXISTS tasks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            is_deleted INTEGER DEFAULT 0
        )
    """)

    conn.commit()
    conn.close()


# Dashboard
@app.route("/")
def dashboard():
    conn = get_db()

    tasks = conn.execute(
        "SELECT * FROM tasks WHERE is_deleted = 0 ORDER BY id DESC"
    ).fetchall()

    trash = conn.execute(
        "SELECT * FROM tasks WHERE is_deleted = 1 ORDER BY id DESC"
    ).fetchall()

    conn.close()

    with open("index.html", "r", encoding="utf-8") as file:
        html = file.read()

    return render_template_string(
        html,
        tasks=tasks,
        trash=trash
    )


# Add task
@app.route("/add", methods=["POST"])
def add_task():
    title = request.form.get("title", "").strip()

    if title:
        conn = get_db()
        conn.execute(
            "INSERT INTO tasks (title) VALUES (?)",
            (title,)
        )
        conn.commit()
        conn.close()

    return redirect(url_for("dashboard"))


# Move task to trash
@app.route("/delete/<int:task_id>", methods=["POST"])
def delete_task(task_id):
    conn = get_db()

    conn.execute(
        "UPDATE tasks SET is_deleted = 1 WHERE id = ?",
        (task_id,)
    )

    conn.commit()
    conn.close()

    return redirect(url_for("dashboard"))


# Restore task
@app.route("/restore/<int:task_id>", methods=["POST"])
def restore_task(task_id):
    conn = get_db()

    conn.execute(
        "UPDATE tasks SET is_deleted = 0 WHERE id = ?",
        (task_id,)
    )

    conn.commit()
    conn.close()

    return redirect(url_for("dashboard"))


# Permanently remove task
@app.route("/permanent-delete/<int:task_id>", methods=["POST"])
def permanent_delete(task_id):
    conn = get_db()

    conn.execute(
        "DELETE FROM tasks WHERE id = ? AND is_deleted = 1",
        (task_id,)
    )

    conn.commit()
    conn.close()

    return redirect(url_for("dashboard"))


if __name__ == "__main__":
    init_db()
    app.run(debug=True)