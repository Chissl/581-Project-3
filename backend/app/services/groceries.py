"""
groceries.py
Description: Business rules for the shared grocery list. Blocks adding something
             that's already on the list so nobody buys it twice.
Authors: Group 12 (Will Godderz et al.)
Created: 2026-11-30
"""

from app.data import groceries as data
from app.services.errors import AppError, NotFound
from app.services.households import require_household
from app.services import validation as check


def _own(user, item_id):
    household_id = require_household(user)
    item = data.get(item_id)
    if not item or item["household_id"] != household_id:
        raise NotFound("That item isn't on your list")


def list_all(user):
    household_id = require_household(user)
    return [{k: v for k, v in i.items() if k != "household_id"} for i in data.list_for_household(household_id)]


def add(user, name):
    household_id = require_household(user)
    name = check.text(name, "name", "Type what you need", max_len=60)
    existing = data.find_unbought(household_id, name)
    if existing:
        raise AppError(f"{existing['name']} is already on the list", field="name")
    return data.add(household_id, name, user["id"])


def set_bought(user, item_id, bought):
    _own(user, item_id)
    data.set_bought(item_id, bool(bought))


def delete(user, item_id):
    _own(user, item_id)
    data.delete(item_id)


def clear_bought(user):
    data.delete_bought(require_household(user))
