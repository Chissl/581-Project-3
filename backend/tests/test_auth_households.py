"""
test_auth_households.py
Description: End-to-end API tests for accounts and households. Needs the local
             Postgres running (docker compose up -d db); skips itself otherwise.
Authors: Group 12 (Will Godderz et al.)
Created: 2026-11-30
"""

import uuid

import pytest
from fastapi.testclient import TestClient

from app.data import db
from app.main import app
from app.services.households import normalize_code


@pytest.fixture(scope="module")
def make_client():
    # the outer client runs app startup (opens the DB pool) once for the module;
    # each extra client is just a separate cookie jar, i.e. a separate person
    try:
        base = TestClient(app)
        base.__enter__()
    except Exception:
        pytest.skip("database not reachable")
    yield lambda: TestClient(app)
    base.__exit__(None, None, None)


def unique_email():
    return f"test-{uuid.uuid4().hex[:10]}@example.com"


def register(client, name="Test User", email=None, password="password123"):
    return client.post(
        "/api/auth/register",
        json={"email": email or unique_email(), "name": name, "password": password},
    )


def test_register_sets_cookie_and_me_works(make_client):
    c = make_client()
    r = register(c)
    assert r.status_code == 201
    assert "rm_session" in r.cookies
    assert c.get("/api/auth/me").json()["user"]["name"] == "Test User"


def test_password_is_hashed(make_client):
    c = make_client()
    email = unique_email()
    register(c, email=email)
    with db.pool.connection() as conn:
        stored = conn.execute("SELECT password_hash FROM users WHERE email = %s", (email,)).fetchone()
    assert stored["password_hash"] != "password123"
    assert stored["password_hash"].startswith("$2")  # bcrypt prefix


def test_register_validation_points_at_field(make_client):
    c = make_client()
    r = register(c, password="short")
    assert r.status_code == 400
    assert r.json()["field"] == "password"


def test_duplicate_email_rejected(make_client):
    email = unique_email()
    register(make_client(), email=email)
    r = register(make_client(), email=email.upper())
    assert r.status_code == 400 and r.json()["field"] == "email"


def test_login_logout(make_client):
    email = unique_email()
    register(make_client(), email=email)

    c = make_client()
    assert c.post("/api/auth/login", json={"email": email, "password": "wrong-pass"}).status_code == 401
    assert c.post("/api/auth/login", json={"email": email, "password": "password123"}).status_code == 200
    assert c.get("/api/auth/me").status_code == 200
    c.post("/api/auth/logout")
    assert c.get("/api/auth/me").status_code == 401


def test_create_and_join_household(make_client):
    owner, roommate = make_client(), make_client()
    register(owner, name="Owner")
    register(roommate, name="Roomie")

    assert owner.get("/api/households/me").json()["household"] is None
    house = owner.post("/api/households", json={"name": "Test House"}).json()["household"]
    assert len(house["members"]) == 1

    # lowercase, no dash should still work
    code = house["join_code"].replace("-", "").lower()
    joined = roommate.post("/api/households/join", json={"code": code}).json()["household"]
    assert joined["id"] == house["id"]
    assert [m["name"] for m in joined["members"]] == ["Owner", "Roomie"]


def test_bad_code_and_logged_out(make_client):
    c = make_client()
    assert c.get("/api/households/me").status_code == 401
    register(c)
    r = c.post("/api/households/join", json={"code": "ZZZ-ZZZ"})
    assert r.status_code == 400 and r.json()["field"] == "code"


def test_normalize_code():
    assert normalize_code(" k7q 2mx ") == "K7Q-2MX"
    assert normalize_code("K7Q-2MX") == "K7Q-2MX"
