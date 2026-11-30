"""
conftest.py
Description: Shared pytest fixtures. `make_client` gives each test a fresh
             "person" (their own cookie jar) against the real local database.
Authors: Group 12 (Will Godderz et al.)
Created: 2026-11-30
"""

import uuid

import pytest
from fastapi.testclient import TestClient

from app.main import app


@pytest.fixture(scope="session")
def make_client():
    # the outer client runs app startup (opens the DB pool) once for the session
    try:
        base = TestClient(app)
        base.__enter__()
    except Exception:
        pytest.skip("database not reachable (run: docker compose up -d db)")
    yield lambda: TestClient(app)
    base.__exit__(None, None, None)


def unique_email():
    return f"test-{uuid.uuid4().hex[:10]}@example.com"


def register(client, name="Test User", email=None, password="password123"):
    return client.post(
        "/api/auth/register",
        json={"email": email or unique_email(), "name": name, "password": password},
    )
