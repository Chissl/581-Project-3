"""
chores.py
Description: SQL for household chores.
Outputs: chore rows {id, household_id, title, assignee_id, due_on, done}
Authors: Group 12 (Will Godderz et al.)
Created: 2026-11-30
"""

from app.data.db import pool

COLUMNS = "id, household_id, title, assignee_id, due_on, done_at IS NOT NULL AS done"


def create(household_id, title, assignee_id, due_on):
    with pool.connection() as conn:
        return conn.execute(
            "INSERT INTO chores (household_id, title, assignee_id, due_on)"
            " VALUES (%s, %s, %s, %s) RETURNING id",
            (household_id, title, assignee_id, due_on),
        ).fetchone()["id"]


def list_for_household(household_id):
    with pool.connection() as conn:
        return conn.execute(
            f"SELECT {COLUMNS} FROM chores WHERE household_id = %s ORDER BY due_on, id",
            (household_id,),
        ).fetchall()


def get(chore_id):
    with pool.connection() as conn:
        return conn.execute(f"SELECT {COLUMNS} FROM chores WHERE id = %s", (chore_id,)).fetchone()


def update(chore_id, title, assignee_id, due_on):
    with pool.connection() as conn:
        conn.execute(
            "UPDATE chores SET title = %s, assignee_id = %s, due_on = %s WHERE id = %s",
            (title, assignee_id, due_on, chore_id),
        )


def set_done(chore_id, done):
    with pool.connection() as conn:
        conn.execute(
            "UPDATE chores SET done_at = CASE WHEN %s THEN now() ELSE NULL END WHERE id = %s",
            (done, chore_id),
        )


def delete(chore_id):
    with pool.connection() as conn:
        conn.execute("DELETE FROM chores WHERE id = %s", (chore_id,))
