"""
chores.py
Description: Business rules for chores — create/edit with an assignee and due
             date, mark done or not done, delete. Scoped to the user's household.
Authors: Group 12 (Will Godderz et al.)
Created: 2026-11-30
"""

from app.data import chores as data
from app.services.errors import NotFound
from app.services.households import require_household
from app.services import validation as check


def _clean(household_id, title, assignee_id, due_on):
    return (
        check.text(title, "title", "Name the chore"),
        check.member(household_id, assignee_id, "assignee_id", "Pick who's doing it"),
        check.day(due_on, "due_on", "Pick a due date"),
    )


def _own(user, chore_id):
    household_id = require_household(user)
    chore = data.get(chore_id)
    if not chore or chore["household_id"] != household_id:
        raise NotFound("That chore doesn't exist")
    return household_id


def list_all(user):
    household_id = require_household(user)
    return [{k: v for k, v in c.items() if k != "household_id"} for c in data.list_for_household(household_id)]


def create(user, title, assignee_id, due_on):
    household_id = require_household(user)
    return data.create(household_id, *_clean(household_id, title, assignee_id, due_on))


def update(user, chore_id, title, assignee_id, due_on):
    household_id = _own(user, chore_id)
    data.update(chore_id, *_clean(household_id, title, assignee_id, due_on))


def set_done(user, chore_id, done):
    _own(user, chore_id)
    data.set_done(chore_id, bool(done))


def delete(user, chore_id):
    _own(user, chore_id)
    data.delete(chore_id)
