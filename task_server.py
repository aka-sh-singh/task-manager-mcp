from fastmcp import FastMCP
import sqlite3
import os
import json

mcp = FastMCP(name="TaskManager")

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "tasks.db")
PRIORITY_PATH = os.path.join(BASE_DIR, "priorities.json")


def init_db():
    with sqlite3.connect(DB_PATH) as c:
        c.execute("""
        CREATE TABLE IF NOT EXISTS tasks(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            description TEXT DEFAULT '',
            priority TEXT DEFAULT 'medium',
            status TEXT DEFAULT 'pending',
            created_at TEXT NOT NULL
        )
        """)

init_db()


@mcp.tool
def add_task(title, created_at, description="", priority="medium"):
    """
    Add a new task.

    Before calling this tool, consult resource:
    task://priorities

    Priority must match available priority levels.
    """

    with sqlite3.connect(DB_PATH) as c:
        cur = c.execute(
            """
            INSERT INTO tasks(title, description, priority, status, created_at)
            VALUES (?, ?, ?, 'pending', ?)
            """,
            (title, description, priority, created_at)
        )

        return {"status": "ok", "task_id": cur.lastrowid}


@mcp.tool()
def list_tasks():
    """List all tasks"""

    with sqlite3.connect(DB_PATH) as c:
        cur = c.execute(
            "SELECT id, title, description, priority, status, created_at FROM tasks ORDER BY id ASC"
        )

        cols = [d[0] for d in cur.description]
        return [dict(zip(cols, r)) for r in cur.fetchall()]


@mcp.tool()
def complete_task(task_id):
    """Mark a task as completed"""

    with sqlite3.connect(DB_PATH) as c:
        c.execute(
            "UPDATE tasks SET status='completed' WHERE id=?",
            (task_id,)
        )

    return {"status": "ok", "task_id": task_id, "message": "Task marked completed"}


@mcp.tool()
def tasks_by_status(status):
    """Get tasks filtered by status (pending or completed)"""

    with sqlite3.connect(DB_PATH) as c:
        cur = c.execute(
            """
            SELECT id, title, description, priority, status, created_at
            FROM tasks
            WHERE status=?
            ORDER BY created_at ASC
            """,
            (status,)
        )

        cols = [d[0] for d in cur.description]
        return [dict(zip(cols, r)) for r in cur.fetchall()]


@mcp.resource("task://priorities", mime_type="application/json")
def priorities():
    """
    Resource describing valid task priority levels
    """

    if not os.path.exists(PRIORITY_PATH):
        return "{}"

    with open(PRIORITY_PATH, "r", encoding="utf-8") as f:
        return f.read()


if __name__ == "__main__":
    mcp.run(transport='http', host='0.0.0.0', port=8000)