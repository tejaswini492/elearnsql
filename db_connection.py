"""
Database connection and initialization helper for E-Learn (SQLite 3).
Supports local development (database/elearning.db) and Render persistent disk
(/var/data/elearning.db), with PRAGMA foreign_keys = ON on every connection.
"""

import os
import sqlite3
import sys
import threading

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATABASE_DIR = os.path.join(BASE_DIR, "database")
DEFAULT_DB_PATH = os.path.join(DATABASE_DIR, "elearning.db")
RENDER_DISK_DIR = "/var/data"
RENDER_DB_PATH = "/var/data/elearning.db"

_init_lock = threading.Lock()


def get_db_path():
    """Return the configured SQLite database file path."""
    env_path = os.environ.get("DATABASE_PATH", "").strip()
    if env_path:
        return env_path
    if os.path.isdir(RENDER_DISK_DIR):
        return RENDER_DB_PATH
    return DEFAULT_DB_PATH


def get_db_connection():
    """Open a SQLite connection with Row factory and foreign key enforcement."""
    db_path = get_db_path()
    db_dir = os.path.dirname(os.path.abspath(db_path))
    if db_dir:
        os.makedirs(db_dir, exist_ok=True)
    conn = sqlite3.connect(db_path, timeout=15.0)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    conn.execute("PRAGMA busy_timeout = 5000;")
    return conn


def _read_sql_file(filename):
    """Read a SQL script from the database/ directory."""
    filepath = os.path.join(DATABASE_DIR, filename)
    with open(filepath, "r", encoding="utf-8") as f:
        return f.read()


def init_db(reset=False):
    """
    Initialize the SQLite database from schema.sql, views.sql, and sample_data.sql.
    When reset=False, initialization runs ONLY if the database/tables do not exist
    yet, ensuring existing records are never overwritten across server restarts.
    """
    with _init_lock:
        db_path = get_db_path()
        if not reset and os.path.exists(db_path):
            conn = get_db_connection()
            try:
                existing = conn.execute(
                    "SELECT name FROM sqlite_master WHERE type='table' AND name='Student';"
                ).fetchone()
                if existing:
                    return False
            finally:
                conn.close()

        if reset and os.path.exists(db_path):
            os.remove(db_path)

        conn = get_db_connection()
        try:
            conn.executescript(_read_sql_file("schema.sql"))
            conn.executescript(_read_sql_file("views.sql"))
            conn.executescript(_read_sql_file("sample_data.sql"))
            conn.commit()
            return True
        finally:
            conn.close()


if __name__ == "__main__":
    force_reset = "--reset" in sys.argv
    created = init_db(reset=force_reset)
    status = "created/reset" if created else "already initialized (preserved existing data)"
    print(f"Database {status} at: {get_db_path()}")
