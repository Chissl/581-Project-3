"""
groceries.py
Description: SQL for the shared grocery list.
Outputs: item rows {id, household_id, name, added_by, bought}
Authors: Group 12 (Will Godderz et al.)
Created: 2026-11-30
"""

from app.data.db import pool

COLUMNS = "id, household_id, name, added_by, bought"


def add(household_id, name, added_by):
    with pool.connection() as conn:
        return conn.execute(
            "INSERT INTO grocery_items (household_id, name, added_by) VALUES (%s, %s, %s) RETURNING id",
            (household_id, name, added_by),
        ).fetchone()["id"]


def list_for_household(household_id):
    with pool.connection() as conn:
        # still-to-buy first, newest at the top of each group
        return conn.execute(
            f"SELECT {COLUMNS} FROM grocery_items WHERE household_id = %s"
            " ORDER BY bought, created_at DESC, id DESC",
            (household_id,),
        ).fetchall()


def find_unbought(household_id, name):
    with pool.connection() as conn:
        return conn.execute(
            "SELECT id, name FROM grocery_items"
            " WHERE household_id = %s AND NOT bought AND lower(name) = lower(%s)",
            (household_id, name),
        ).fetchone()


def get(item_id):
    with pool.connection() as conn:
        return conn.execute(f"SELECT {COLUMNS} FROM grocery_items WHERE id = %s", (item_id,)).fetchone()


def set_bought(item_id, bought):
    with pool.connection() as conn:
        conn.execute("UPDATE grocery_items SET bought = %s WHERE id = %s", (bought, item_id))


def delete(item_id):
    with pool.connection() as conn:
        conn.execute("DELETE FROM grocery_items WHERE id = %s", (item_id,))


def delete_bought(household_id):
    with pool.connection() as conn:
        conn.execute("DELETE FROM grocery_items WHERE household_id = %s AND bought", (household_id,))
