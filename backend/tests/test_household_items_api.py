"""
test_household_items_api.py
Description: Tests for chores, groceries and calendar events, plus the event
             time rules (overnight quiet hours) which need no database.
Authors: Group 12 (Will Godderz et al.)
Created: 2026-11-30
"""

from datetime import date, datetime

import pytest

from app.services.errors import AppError
from app.services.events import build_times
from tests.conftest import register

TODAY = date.today().isoformat()


# ---- event time rules (no DB) ----

def test_event_without_end():
    start, end = build_times("2026-12-04", "18:00", None)
    assert start == datetime(2026, 12, 4, 18, 0) and end is None


def test_overnight_end_rolls_to_next_day():
    start, end = build_times("2026-12-02", "22:00", "08:00")
    assert end == datetime(2026, 12, 3, 8, 0)


@pytest.mark.parametrize("day, start, end, field", [
    ("", "18:00", None, "date"),
    ("2026-12-04", "6pm", None, "start"),
    ("2026-12-04", "18:00", "18:00", "end"),
])
def test_event_time_errors(day, start, end, field):
    with pytest.raises(AppError) as err:
        build_times(day, start, end)
    assert err.value.field == field


# ---- API ----

@pytest.fixture
def pair(make_client):
    """Two roommates in one household: returns (a, b, a_id, b_id)."""
    a, b = make_client(), make_client()
    a_id = register(a, name="Ana").json()["user"]["id"]
    b_id = register(b, name="Ben").json()["user"]["id"]
    code = a.post("/api/households", json={"name": "Test"}).json()["household"]["join_code"]
    b.post("/api/households/join", json={"code": code})
    return a, b, a_id, b_id


def test_chore_lifecycle(pair):
    a, b, a_id, b_id = pair
    r = a.post("/api/chores", json={"title": "Take out trash", "assignee_id": b_id, "due_on": TODAY})
    assert r.status_code == 201
    chore_id = r.json()["id"]

    chore = b.get("/api/chores").json()["chores"][0]
    assert chore["assignee_id"] == b_id and chore["done"] is False

    b.post(f"/api/chores/{chore_id}/done", json={"done": True})
    assert a.get("/api/chores").json()["chores"][0]["done"] is True

    a.put(f"/api/chores/{chore_id}", json={"title": "Trash + recycling", "assignee_id": a_id, "due_on": TODAY})
    assert a.get("/api/chores").json()["chores"][0]["title"] == "Trash + recycling"

    assert a.delete(f"/api/chores/{chore_id}").status_code == 200
    assert a.get("/api/chores").json()["chores"] == []


def test_chore_validation(pair):
    a, _, a_id, _ = pair
    assert a.post("/api/chores", json={"title": "", "assignee_id": a_id, "due_on": TODAY}).json()["field"] == "title"
    assert a.post("/api/chores", json={"title": "x", "assignee_id": 999999, "due_on": TODAY}).json()["field"] == "assignee_id"
    assert a.post("/api/chores", json={"title": "x", "assignee_id": a_id, "due_on": "soon"}).json()["field"] == "due_on"


def test_groceries(pair):
    a, b, *_ = pair
    item_id = a.post("/api/groceries", json={"name": "Oat milk"}).json()["id"]

    dup = b.post("/api/groceries", json={"name": "oat milk "})
    assert dup.status_code == 400 and dup.json()["field"] == "name"

    b.post(f"/api/groceries/{item_id}/bought", json={"bought": True})
    assert a.get("/api/groceries").json()["items"][0]["bought"] is True
    # once it's bought, adding it again is fine
    assert b.post("/api/groceries", json={"name": "Oat milk"}).status_code == 201

    a.delete("/api/groceries/bought")
    items = a.get("/api/groceries").json()["items"]
    assert len(items) == 1 and items[0]["bought"] is False


def test_events(pair):
    a, b, *_ = pair
    r = a.post("/api/events", json={"title": "Finals quiet hours", "kind": "quiet",
                                     "date": "2026-12-02", "start": "22:00", "end": "08:00"})
    assert r.status_code == 201
    event = b.get("/api/events").json()["events"][0]
    assert event["starts_at"] == "2026-12-02T22:00"
    assert event["ends_at"] == "2026-12-03T08:00"

    a.put(f"/api/events/{event['id']}", json={"title": "Party", "kind": "party",
                                               "date": "2026-12-05", "start": "21:00"})
    event = b.get("/api/events").json()["events"][0]
    assert event["kind"] == "party" and event["ends_at"] is None

    assert a.post("/api/events", json={"title": "x", "kind": "rave", "date": TODAY, "start": "20:00"}).json()["field"] == "kind"
    assert b.delete(f"/api/events/{event['id']}").status_code == 200


def test_items_locked_to_household(pair, make_client):
    a, _, a_id, _ = pair
    chore_id = a.post("/api/chores", json={"title": "Dishes", "assignee_id": a_id, "due_on": TODAY}).json()["id"]
    item_id = a.post("/api/groceries", json={"name": "Eggs"}).json()["id"]

    stranger = make_client()
    register(stranger)
    stranger.post("/api/households", json={"name": "Elsewhere"})
    assert stranger.get("/api/chores").json()["chores"] == []
    assert stranger.post(f"/api/chores/{chore_id}/done", json={"done": True}).status_code == 404
    assert stranger.delete(f"/api/groceries/{item_id}").status_code == 404
