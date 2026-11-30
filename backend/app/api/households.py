"""
households.py
Description: /api/households routes — create, join by code, and get my household.
Outputs: {"household": {id, name, join_code, members: [...]}} (household is null if none)
Authors: Group 12 (Will Godderz et al.)
Created: 2026-11-30
"""

from fastapi import APIRouter, Depends
from pydantic import BaseModel

from app.api.deps import current_user
from app.services import households

router = APIRouter(prefix="/households")


class CreateBody(BaseModel):
    name: str = ""


class JoinBody(BaseModel):
    code: str = ""


@router.get("/me")
def mine(user=Depends(current_user)):
    return {"household": households.mine(user)}


@router.post("", status_code=201)
def create(body: CreateBody, user=Depends(current_user)):
    households.create(user, body.name)
    return {"household": households.mine(user)}


@router.post("/join")
def join(body: JoinBody, user=Depends(current_user)):
    households.join(user, body.code)
    return {"household": households.mine(user)}
