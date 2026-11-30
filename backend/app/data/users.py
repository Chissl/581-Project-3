"""
users.py
Description: SQL for the users table.
Outputs: user rows as dicts (id, email, name, password_hash)
Authors: Group 12 (Will Godderz et al.)
Created: 2026-11-30
"""

from app.data.db import pool


def create(email, name, password_hash):
    with pool.connection() as conn:
        return conn.execute(
            "INSERT INTO users (email, name, password_hash) VALUES (%s, %s, %s)"
            " RETURNING id, email, name",
            (email, name, password_hash),
        ).fetchone()


def delete_by_email_suffix(suffix):
    """Remove users whose email ends with `suffix` plus every household they're in.
    Only used by seed.py to reset the demo data."""
    pattern = f"%{suffix}"
    with pool.connection() as conn:
        with conn.transaction():
            # households first: that cascades their expenses, chores, events, etc.
            conn.execute(
                "DELETE FROM households WHERE id IN (SELECT m.household_id FROM household_members m"
                " JOIN users u ON u.id = m.user_id WHERE u.email LIKE %s)",
                (pattern,),
            )
            conn.execute("DELETE FROM users WHERE email LIKE %s", (pattern,))


def get_by_email(email):
    with pool.connection() as conn:
        return conn.execute(
            "SELECT id, email, name, password_hash FROM users WHERE email = %s", (email,)
        ).fetchone()
