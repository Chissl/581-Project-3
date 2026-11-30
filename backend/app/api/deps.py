"""
deps.py
Description: Shared FastAPI helpers — the session cookie and the "who is logged in"
             dependency that protected routes use.
Authors: Group 12 (Will Godderz et al.)
Created: 2026-11-30
"""

from fastapi import Request, Response

from app.config import COOKIE_SECURE
from app.services import auth

COOKIE_NAME = "rm_session"


def current_user(request: Request):
    return auth.current_user(request.cookies.get(COOKIE_NAME))


def set_session_cookie(response: Response, token):
    response.set_cookie(
        COOKIE_NAME,
        token,
        max_age=auth.SESSION_DAYS * 24 * 3600,
        httponly=True,  # JS can't read it, so XSS can't steal it
        samesite="lax",
        secure=COOKIE_SECURE,
    )


def clear_session_cookie(response: Response):
    response.delete_cookie(COOKIE_NAME)
