"""
sessions.py
Description: SQL for login sessions. A session is a random token tied to a user.
Authors: Group 12 (Will Godderz et al.)
Created: 2026-11-30
"""

from app.data.db import pool


def create(token, user_id, expires_at):
    with pool.connection() as conn:
        conn.execute(
            "INSERT INTO sessions (token, user_id, expires_at) VALUES (%s, %s, %s)",
            (token, user_id, expires_at),
        )


def get_user(token):
    """Return the user behind a token, or None if it's missing or expired."""
    with pool.connection() as conn:
        return conn.execute(
            "SELECT u.id, u.email, u.name FROM sessions s"
            " JOIN users u ON u.id = s.user_id"
            " WHERE s.token = %s AND s.expires_at > now()",
            (token,),
        ).fetchone()


def delete(token):
    with pool.connection() as conn:
        conn.execute("DELETE FROM sessions WHERE token = %s", (token,))
