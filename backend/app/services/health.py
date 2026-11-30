"""
health.py
Description: Business-layer health check. Reports whether the app can reach the database.
Outputs: dict like {"status": "ok", "database": "ok"}
Authors: Group 12 (Will Godderz et al.)
Created: 2026-11-30
"""

from app.data import db


def check():
    try:
        db_ok = db.ping()
    except Exception:
        db_ok = False
    return {"status": "ok", "database": "ok" if db_ok else "unreachable"}
