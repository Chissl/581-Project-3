"""
households.py
Description: Creating and joining households, and the membership check every
             household-scoped request goes through. For the MVP a user belongs
             to one household at a time.
Authors: Group 12 (Will Godderz et al.)
Created: 2026-11-30
"""

import re
import secrets

from app.data import households
from app.services.errors import AppError, NotFound

# no 0/O or 1/I/L so codes are easy to read out loud
CODE_ALPHABET = "ABCDEFGHJKMNPQRSTUVWXYZ23456789"


def new_join_code():
    while True:
        raw = "".join(secrets.choice(CODE_ALPHABET) for _ in range(6))
        code = f"{raw[:3]}-{raw[3:]}"
        if not households.code_exists(code):
            return code


def normalize_code(code):
    """Accept 'k7q2mx', 'K7Q 2MX', 'k7q-2mx' and turn them all into 'K7Q-2MX'."""
    raw = re.sub(r"[^A-Za-z0-9]", "", code or "").upper()
    return f"{raw[:3]}-{raw[3:]}" if len(raw) == 6 else raw


def create(user, name):
    name = (name or "").strip()
    if not name:
        raise AppError("Give your household a name", field="name")
    if len(name) > 60:
        raise AppError("Keep the name under 60 characters", field="name")
    if households.get_for_user(user["id"]):
        raise AppError("You're already in a household")
    return households.create_with_owner(name, new_join_code(), user["id"])


def join(user, code):
    code = normalize_code(code)
    if not code:
        raise AppError("Enter the code your roommate shared", field="code")
    house = households.get_by_code(code)
    if not house:
        raise AppError("No household matches that code", field="code")
    current = households.get_for_user(user["id"])
    if current and current["id"] != house["id"]:
        raise AppError("You're already in a different household")
    households.add_member(house["id"], user["id"])
    return house


def mine(user):
    """The user's household plus its members, or None if they haven't joined one."""
    house = households.get_for_user(user["id"])
    if not house:
        return None
    return {**house, "members": households.list_members(house["id"])}


def require_household(user):
    """Return the user's household id or stop the request. Every expense/chore/
    grocery/event endpoint scopes its queries to this id, so data never leaks
    between houses."""
    house = households.get_for_user(user["id"])  # only finds it if they're a member
    if not house:
        raise NotFound("Join or create a household first")
    return house["id"]
