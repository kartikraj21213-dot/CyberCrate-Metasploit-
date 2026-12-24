"""CyberCrate SQLite database manager."""

import sqlite3
from pathlib import Path
from datetime import datetime, timezone
from contextlib import contextmanager


class DatabaseManager:
    def __init__(self, database_path):
        self.database_path = Path(database_path)
        self.database_path.parent.mkdir(parents=True, exist_ok=True)
        self.initialize()

    def connect(self):
        connection = sqlite3.connect(self.database_path)
        connection.row_factory = sqlite3.Row
        return connection

    @contextmanager
    def connection_scope(self):
        """Manage transaction and always close the SQLite connection."""
        connection = self.connect()

        try:
            yield connection
            connection.commit()
        except Exception:
            connection.rollback()
            raise
        finally:
            connection.close()

    def initialize(self):
        with self.connection_scope() as connection:
            connection.execute("""
                CREATE TABLE IF NOT EXISTS assessments (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    title TEXT NOT NULL,
                    category TEXT NOT NULL,
                    description TEXT,
                    status TEXT DEFAULT 'Open',
                    created_at TEXT NOT NULL
                )
            """)

    def add_assessment(self, title, category, description=""):
        timestamp = datetime.now(timezone.utc).isoformat()

        with self.connection_scope() as connection:
            cursor = connection.execute("""
                INSERT INTO assessments
                (title, category, description, created_at)
                VALUES (?, ?, ?, ?)
            """, (title, category, description, timestamp))

            return cursor.lastrowid

    def list_assessments(self):
        with self.connection_scope() as connection:
            return connection.execute("""
                SELECT * FROM assessments ORDER BY id DESC
            """).fetchall()

    def close_assessment(self, record_id):
        with self.connection_scope() as connection:
            cursor = connection.execute("""
                UPDATE assessments
                SET status = 'Closed'
                WHERE id = ?
            """, (record_id,))

            return cursor.rowcount > 0
