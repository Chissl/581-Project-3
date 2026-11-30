"""
auth.py
Description: /api/auth routes — register, login, logout, and "who am I".
Inputs: JSON bodies {email, name, password}
Outputs: {"user": {id, email, name}}
Authors: Group 12 (Will Godderz et al.)
Created: 2026-11-30
"""

from fastapi import APIRouter, Depends, Request, Response
from pydantic import BaseModel

from app.api.deps import COOKIE_NAME, clear_session_cookie, current_user, set_session_cookie
from app.services import auth

router = APIRouter(prefix="/auth")


# fields default to "" so the service layer gives the friendly error, not a 422
class RegisterBody(BaseModel):
    email: str = ""
    name: str = ""
    password: str = ""


class LoginBody(BaseModel):
    email: str = ""
    password: str = ""


@router.post("/register", status_code=201)
def register(body: RegisterBody, response: Response):
    user, token = auth.register(body.email, body.name, body.password)
    set_session_cookie(response, token)
    return {"user": user}


@router.post("/login")
def login(body: LoginBody, response: Response):
    user, token = auth.login(body.email, body.password)
    set_session_cookie(response, token)
    return {"user": user}


@router.post("/logout")
def logout(request: Request, response: Response):
    auth.logout(request.cookies.get(COOKIE_NAME))
    clear_session_cookie(response)
    return {"ok": True}


@router.get("/me")
def me(user=Depends(current_user)):
    return {"user": user}
