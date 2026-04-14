import sqlite3
import os

DB_PATH = os.path.join(os.path.dirname(__file__), "rps.db")


def get_connection() -> sqlite3.Connection:
    """Return a new SQLite connection with row_factory set."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row          # rows accessible by column name
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db() -> None:
    """Create all tables if they do not already exist."""
    with get_connection() as conn:
        conn.executescript("""
            CREATE TABLE IF NOT EXISTS students (
                id            INTEGER PRIMARY KEY AUTOINCREMENT,
                full_name     TEXT    NOT NULL,
                matric_number TEXT    NOT NULL UNIQUE,
                department    TEXT    NOT NULL,
                level         TEXT    NOT NULL
            );

            CREATE TABLE IF NOT EXISTS courses (
                id           INTEGER PRIMARY KEY AUTOINCREMENT,
                course_code  TEXT    NOT NULL UNIQUE,
                course_title TEXT    NOT NULL,
                credit_unit  INTEGER NOT NULL CHECK(credit_unit BETWEEN 1 AND 6),
                semester     TEXT    NOT NULL CHECK(semester IN ('First','Second')),
                level        TEXT    NOT NULL CHECK(level IN ('100','200','300','400','500'))
            );
        """)
    print(f"[RPS] Database ready → {DB_PATH}")
