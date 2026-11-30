"""
events.py
Description: SQL for house calendar events.
             Times are "wall clock" (what the roommate typed, e.g. 2026-12-04T18:00).
             We store them as UTC and read them back as UTC, so the value round-trips
             exactly no matter what timezone the database server is in.
Outputs: event rows {id, household_id, title, kind, starts_at, ends_at, created_by}
         with starts_at/ends_at as "YYYY-MM-DDTHH:MM" strings
Authors: Group 12 (Will Godderz et al.)
Created: 2026-11-30
"""

from app.data.db import pool

COLUMNS = """
    id, household_id, title, kind, created_by,
    to_char(starts_at AT TIME ZONE 'UTC', 'YYYY-MM-DD"T"HH24:MI') AS starts_at,
    to_char(ends_at AT TIME ZONE 'UTC', 'YYYY-MM-DD"T"HH24:MI') AS ends_at
"""


def create(household_id, title, kind, starts_at, ends_at, created_by):
    with pool.connection() as conn:
        return conn.execute(
            "INSERT INTO events (household_id, title, kind, starts_at, ends_at, created_by)"
            " VALUES (%s, %s, %s, %s::timestamp AT TIME ZONE 'UTC',"
            " %s::timestamp AT TIME ZONE 'UTC', %s) RETURNING id",
            (household_id, title, kind, starts_at, ends_at, created_by),
        ).fetchone()["id"]


def list_for_household(household_id):
    with pool.connection() as conn:
        return conn.execute(
            f"SELECT {COLUMNS} FROM events WHERE household_id = %s ORDER BY starts_at, id",
            (household_id,),
        ).fetchall()


def get(event_id):
    with pool.connection() as conn:
        return conn.execute(f"SELECT {COLUMNS} FROM events WHERE id = %s", (event_id,)).fetchone()


def update(event_id, title, kind, starts_at, ends_at):
    with pool.connection() as conn:
        conn.execute(
            "UPDATE events SET title = %s, kind = %s,"
            " starts_at = %s::timestamp AT TIME ZONE 'UTC',"
            " ends_at = %s::timestamp AT TIME ZONE 'UTC' WHERE id = %s",
            (title, kind, starts_at, ends_at, event_id),
        )


def delete(event_id):
    with pool.connection() as conn:
        conn.execute("DELETE FROM events WHERE id = %s", (event_id,))
