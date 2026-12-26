"""SQLite persistence for one synthetic task graph."""
import sqlite3
from contextlib import closing
from scheduler import Task


class TaskStore:
    def __init__(self, path):
        self.path = path
        with closing(self.connect()) as db, db:
            db.executescript("""
              CREATE TABLE IF NOT EXISTS tasks (
                id TEXT PRIMARY KEY, title TEXT NOT NULL,
                priority INTEGER NOT NULL CHECK (priority BETWEEN 1 AND 5)
              );
              CREATE TABLE IF NOT EXISTS dependencies (
                task_id TEXT REFERENCES tasks(id),
                prerequisite_id TEXT REFERENCES tasks(id),
                PRIMARY KEY(task_id, prerequisite_id)
              );
            """)

    def connect(self):
        db = sqlite3.connect(self.path)
        db.execute("PRAGMA foreign_keys = ON")
        return db

    def replace(self, tasks):
        """Save a validated graph atomically; leave the old graph on failure."""
        with closing(self.connect()) as db, db:
            db.execute("DELETE FROM dependencies")
            db.execute("DELETE FROM tasks")
            db.executemany("INSERT INTO tasks VALUES (?, ?, ?)",
                           [(t.id, t.title, t.priority) for t in tasks])
            db.executemany("INSERT INTO dependencies VALUES (?, ?)",
                           [(t.id, p) for t in tasks for p in t.dependencies])

    def get(self):
        with closing(self.connect()) as db:
            db.execute("BEGIN")
            rows = db.execute("SELECT id, title, priority FROM tasks ORDER BY id").fetchall()
            dep_rows = db.execute("SELECT task_id, prerequisite_id FROM dependencies ORDER BY prerequisite_id").fetchall()
        deps = {key: [] for key, _, _ in rows}
        for key, prereq in dep_rows:
            deps[key].append(prereq)
        return [Task(key, title, priority, tuple(deps[key])) for key, title, priority in rows]
