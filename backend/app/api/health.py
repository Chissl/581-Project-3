"""
health.py
Description: GET /api/health — quick way to confirm the server and DB are up.
Authors: Group 12 (Will Godderz et al.)
Created: 2026-11-30
"""

from fastapi import APIRouter

from app.services import health

router = APIRouter()


@router.get("/health")
def get_health():
    return health.check()
