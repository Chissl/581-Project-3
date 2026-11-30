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


def get_by_email(email):
    with pool.connection() as conn:
        return conn.execute(
            "SELECT id, email, name, password_hash FROM users WHERE email = %s", (email,)
        ).fetchone()
