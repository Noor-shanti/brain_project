"""Local SQLite storage."""
import os
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parent


class ClosingConnection(sqlite3.Connection):
    def __exit__(self, exc_type, exc_value, traceback):
        try:
            return super().__exit__(exc_type, exc_value, traceback)
        finally:
            self.close()


def connect():
    path = os.environ.get('PAYMENT_TRACKER_DB', str(ROOT / 'data' / 'payments.db'))
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(path, factory=ClosingConnection)
    connection.row_factory = sqlite3.Row
    connection.execute('PRAGMA foreign_keys = ON')
    return connection


def initialize():
    with connect() as conn:
        conn.executescript('''
        CREATE TABLE IF NOT EXISTS projects (
          id INTEGER PRIMARY KEY, client TEXT NOT NULL, project TEXT NOT NULL,
          phone TEXT NOT NULL, price INTEGER NOT NULL CHECK(price > 0)
        );
        CREATE TABLE IF NOT EXISTS payments (
          id INTEGER PRIMARY KEY, project_id INTEGER NOT NULL REFERENCES projects(id),
          amount INTEGER NOT NULL CHECK(amount > 0), due_date TEXT NOT NULL,
          paid INTEGER NOT NULL DEFAULT 0 CHECK(paid IN (0,1)),
          actual_date TEXT, last_follow_up TEXT
        );
        ''')


def get_project(conn, project_id):
    return conn.execute('SELECT * FROM projects WHERE id = ?', (project_id,)).fetchone()


def get_payment(conn, payment_id):
    return conn.execute('''SELECT payments.*, projects.client, projects.project, projects.phone,
                            projects.price FROM payments JOIN projects ON projects.id=payments.project_id
                            WHERE payments.id=?''', (payment_id,)).fetchone()


def total(conn, project_id, exclude=None):
    return conn.execute('SELECT COALESCE(SUM(amount),0) FROM payments WHERE project_id=? AND id != ?',
                        (project_id, exclude or -1)).fetchone()[0]
