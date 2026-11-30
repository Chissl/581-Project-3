"""
households.py
Description: SQL for households and their members.
Authors: Group 12 (Will Godderz et al.)
Created: 2026-11-30
"""

from app.data.db import pool


def create_with_owner(name, join_code, user_id):
    """Create the household and add its creator as the first member in one transaction."""
    with pool.connection() as conn:
        with conn.transaction():
            house = conn.execute(
                "INSERT INTO households (name, join_code) VALUES (%s, %s)"
                " RETURNING id, name, join_code",
                (name, join_code),
            ).fetchone()
            conn.execute(
                "INSERT INTO household_members (household_id, user_id) VALUES (%s, %s)",
                (house["id"], user_id),
            )
            return house


def code_exists(join_code):
    with pool.connection() as conn:
        row = conn.execute("SELECT 1 FROM households WHERE join_code = %s", (join_code,))
        return row.fetchone() is not None


def get_by_code(join_code):
    with pool.connection() as conn:
        return conn.execute(
            "SELECT id, name, join_code FROM households WHERE join_code = %s", (join_code,)
        ).fetchone()


def get_for_user(user_id):
    with pool.connection() as conn:
        return conn.execute(
            "SELECT h.id, h.name, h.join_code FROM households h"
            " JOIN household_members m ON m.household_id = h.id"
            " WHERE m.user_id = %s",
            (user_id,),
        ).fetchone()


def add_member(household_id, user_id):
    with pool.connection() as conn:
        conn.execute(
            "INSERT INTO household_members (household_id, user_id) VALUES (%s, %s)"
            " ON CONFLICT DO NOTHING",
            (household_id, user_id),
        )


def list_members(household_id):
    with pool.connection() as conn:
        return conn.execute(
            "SELECT u.id, u.name, u.email FROM household_members m"
            " JOIN users u ON u.id = m.user_id"
            " WHERE m.household_id = %s ORDER BY m.joined_at",
            (household_id,),
        ).fetchall()

