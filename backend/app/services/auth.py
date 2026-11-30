"""
auth.py
Description: Registration, login, logout and session lookup. Passwords are hashed
             with bcrypt (which salts each hash), and sessions are random tokens.
Inputs: raw form values from the API layer
Outputs: user dicts {id, email, name} and session tokens
Authors: Group 12 (Will Godderz et al.)
Created: 2026-11-30
"""

import re
import secrets
from datetime import datetime, timedelta, timezone

import bcrypt

from app.data import sessions, users
from app.services.errors import AppError, Unauthorized

SESSION_DAYS = 30
EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def hash_password(password):
    return bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()


def check_password(password, password_hash):
    return bcrypt.checkpw(password.encode(), password_hash.encode())


def register(email, name, password):
    email = (email or "").strip().lower()
    name = (name or "").strip()
    password = password or ""

    if not name:
        raise AppError("Enter your name", field="name")
    if len(name) > 60:
        raise AppError("Keep your name under 60 characters", field="name")
    if not EMAIL_RE.match(email):
        raise AppError("Enter a valid email address", field="email")
    if len(password) < 8:
        raise AppError("Password needs at least 8 characters", field="password")
    if users.get_by_email(email):
        raise AppError("An account with that email already exists", field="email")

    user = users.create(email, name, hash_password(password))
    return user, start_session(user["id"])


def login(email, password):
    email = (email or "").strip().lower()
    user = users.get_by_email(email)
    # same message either way so we don't reveal which emails have accounts
    if not user or not check_password(password or "", user["password_hash"]):
        raise AppError("Email or password is incorrect", status=401)
    return {k: user[k] for k in ("id", "email", "name")}, start_session(user["id"])


def start_session(user_id):
    token = secrets.token_urlsafe(32)
    expires = datetime.now(timezone.utc) + timedelta(days=SESSION_DAYS)
    sessions.create(token, user_id, expires)
    return token


def logout(token):
    if token:
        sessions.delete(token)


def current_user(token):
    """Return the logged-in user for a session token, or raise Unauthorized."""
    user = sessions.get_user(token) if token else None
    if not user:
        raise Unauthorized()
    return user
