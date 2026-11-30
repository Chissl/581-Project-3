"""
db.py
Description: Postgres connection pool and schema setup. The data access layer
             modules borrow connections from here; nothing else touches the DB.
Authors: Group 12 (Will Godderz et al.)
Created: 2026-11-30
"""

from pathlib import Path

from psycopg.rows import dict_row
from psycopg_pool import ConnectionPool

from app.config import DATABASE_URL

SCHEMA_FILE = Path(__file__).resolve().parents[2] / "schema.sql"

# opened lazily in main.py's startup so importing this module never hits the network
pool = ConnectionPool(DATABASE_URL, open=False, kwargs={"row_factory": dict_row})


def init_schema():
    """Create any missing tables. Runs on every startup."""
    with pool.connection() as conn:
        conn.execute(SCHEMA_FILE.read_text())


def ping():
    """Return True if the database answers a trivial query."""
    with pool.connection() as conn:
        return conn.execute("SELECT 1 AS ok").fetchone()["ok"] == 1
