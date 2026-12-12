import sqlite3
from contextlib import closing
from pathlib import Path

# The database file will be created next to this script.
DB_PATH = Path(__file__).parent / "tasks.db"


def get_connection():
    """Open a connection to the SQLite database."""
    conn = sqlite3.connect(DB_PATH)
    # This lets us read columns by name, like row["name"].
    conn.row_factory = sqlite3.Row
    return conn


def row_to_dict(row):
    """Turn a database row into a dictionary the API can return as JSON."""
    return {
        "id": row["id"],
        "name": row["name"],
        "completed": bool(row["completed"]),  # 0/1 becomes false/true
    }


def init_db():
    """Create the tasks table if it does not exist yet."""
    with closing(get_connection()) as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                completed INTEGER NOT NULL DEFAULT 0
            )
            """
        )
        conn.commit()


def get_all_tasks():
    """Return every task as a list of dictionaries."""
    with closing(get_connection()) as conn:
        rows = conn.execute("SELECT * FROM tasks ORDER BY id").fetchall()
        return [row_to_dict(row) for row in rows]


def get_task(task_id):
    """Return one task, or None if it does not exist."""
    with closing(get_connection()) as conn:
        row = conn.execute(
            "SELECT * FROM tasks WHERE id = ?", (task_id,)
        ).fetchone()
        return row_to_dict(row) if row else None


def add_task(name):
    """Insert a new task (not completed) and return it."""
    with closing(get_connection()) as conn:
        cursor = conn.execute(
            "INSERT INTO tasks (name, completed) VALUES (?, 0)", (name,)
        )
        conn.commit()
        new_id = cursor.lastrowid
    return get_task(new_id)


def update_task_status(task_id, completed):
    """Set a task's completed status. Return the updated task, or None if missing."""
    with closing(get_connection()) as conn:
        cursor = conn.execute(
            "UPDATE tasks SET completed = ? WHERE id = ?",
            (1 if completed else 0, task_id),
        )
        conn.commit()
        if cursor.rowcount == 0:
            return None
    return get_task(task_id)


def delete_task(task_id):
    """Delete a task. Return True if deleted, False if it was not found."""
    with closing(get_connection()) as conn:
        cursor = conn.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
        conn.commit()
        return cursor.rowcount > 0