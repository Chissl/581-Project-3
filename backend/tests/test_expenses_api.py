"""
test_expenses_api.py
Description: End-to-end tests for expenses, balances and payments through the API,
             including the rule that one household can't touch another's data.
Authors: Group 12 (Will Godderz et al.)
Created: 2026-11-30
"""

from datetime import date

import pytest

from tests.conftest import register

TODAY = date.today().isoformat()


@pytest.fixture
def house(make_client):
    """A household with three roommates. Returns (clients, ids) keyed by name."""
    names = ["Will", "Jaydee", "Ethan"]
    clients = {n: make_client() for n in names}
    ids = {n: register(clients[n], name=n).json()["user"]["id"] for n in names}
    code = clients["Will"].post("/api/households", json={"name": "Test"}).json()["household"]["join_code"]
    for n in names[1:]:
        clients[n].post("/api/households/join", json={"code": code})
    return clients, ids


def add(client, paid_by, split_with, amount="30.00", description="Pizza"):
    return client.post(
        "/api/expenses",
        json={
            "description": description,
            "amount": amount,
            "spent_on": TODAY,
            "paid_by": paid_by,
            "split_with": split_with,
        },
    )


def test_add_expense_and_balances(house):
    c, ids = house
    assert add(c["Will"], ids["Will"], list(ids.values())).status_code == 201

    data = c["Jaydee"].get("/api/expenses").json()
    assert len(data["expenses"]) == 1
    assert data["my_balance"] == -1000
    assert {"from": ids["Jaydee"], "to": ids["Will"], "cents": 1000} in data["transfers"]
    assert c["Will"].get("/api/expenses").json()["my_balance"] == 2000


def test_payment_clears_balance(house):
    c, ids = house
    add(c["Will"], ids["Will"], list(ids.values()))
    r = c["Jaydee"].post("/api/payments", json={"to_user": ids["Will"], "amount": "10.00"})
    assert r.status_code == 201

    data = c["Jaydee"].get("/api/expenses").json()
    assert data["my_balance"] == 0
    assert len(data["payments"]) == 1
    assert all(t["from"] != ids["Jaydee"] for t in data["transfers"])


def test_edit_and_delete(house):
    c, ids = house
    add(c["Will"], ids["Will"], list(ids.values()))
    exp_id = c["Will"].get("/api/expenses").json()["expenses"][0]["id"]

    r = c["Ethan"].put(
        f"/api/expenses/{exp_id}",
        json={"description": "Pizza + wings", "amount": "45", "spent_on": TODAY,
              "paid_by": ids["Will"], "split_with": list(ids.values())},
    )
    assert r.status_code == 200
    assert c["Ethan"].get("/api/expenses").json()["my_balance"] == -1500

    assert c["Ethan"].delete(f"/api/expenses/{exp_id}").status_code == 200
    data = c["Ethan"].get("/api/expenses").json()
    assert data["expenses"] == [] and data["my_balance"] == 0


def test_validation_messages(house):
    c, ids = house
    r = add(c["Will"], ids["Will"], list(ids.values()), amount="abc")
    assert r.status_code == 400 and r.json()["field"] == "amount"
    r = add(c["Will"], ids["Will"], [], amount="10")
    assert r.json()["field"] == "split_with"
    r = add(c["Will"], ids["Will"], list(ids.values()), description="  ")
    assert r.json()["field"] == "description"
    r = c["Will"].post("/api/payments", json={"to_user": ids["Will"], "amount": "5"})
    assert r.status_code == 400  # can't pay yourself


def test_other_household_is_locked_out(house, make_client):
    c, ids = house
    add(c["Will"], ids["Will"], list(ids.values()))
    exp_id = c["Will"].get("/api/expenses").json()["expenses"][0]["id"]

    stranger = make_client()
    stranger_id = register(stranger, name="Stranger").json()["user"]["id"]
    stranger.post("/api/households", json={"name": "Elsewhere"})

    assert stranger.get("/api/expenses").json()["expenses"] == []
    assert stranger.delete(f"/api/expenses/{exp_id}").status_code == 404
    # can't add an expense split with people outside their house
    assert add(stranger, stranger_id, [ids["Will"]]).status_code == 400


def test_custom_split_through_api(house):
    c, ids = house
    r = c["Will"].post("/api/expenses", json={
        "description": "Groceries", "amount": "80", "spent_on": TODAY, "paid_by": ids["Will"],
        "custom": {str(ids["Will"]): "20", str(ids["Jaydee"]): "60", str(ids["Ethan"]): ""},
    })
    assert r.status_code == 201
    assert c["Jaydee"].get("/api/expenses").json()["my_balance"] == -6000
    assert c["Ethan"].get("/api/expenses").json()["my_balance"] == 0

    bad = c["Will"].post("/api/expenses", json={
        "description": "Oops", "amount": "80", "spent_on": TODAY, "paid_by": ids["Will"],
        "custom": {str(ids["Will"]): "20"},
    })
    assert bad.status_code == 400 and "short" in bad.json()["error"]
