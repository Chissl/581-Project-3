"""
validation.py
Description: Small input checks shared by the expense, chore and event services,
             so every form gets the same style of error message.
Authors: Group 12 (Will Godderz et al.)
Created: 2026-11-30
"""

from datetime import date, datetime, timedelta

from app.data import households
from app.services.errors import AppError


def text(raw, field, empty_message, max_len=80):
    value = (raw or "").strip()
    if not value:
        raise AppError(empty_message, field=field)
    if len(value) > max_len:
        raise AppError(f"Keep it under {max_len} characters", field=field)
    return value


def day(raw, field, message="Pick a date"):
    try:
        value = date.fromisoformat(str(raw or ""))
    except ValueError:
        raise AppError(message, field=field)
    if value > date.today() + timedelta(days=365 * 2):
        raise AppError("That date is too far away", field=field)
    return value


def clock(raw, field, message="Pick a time"):
    """'18:30' -> time(18, 30)"""
    try:
        return datetime.strptime(str(raw or ""), "%H:%M").time()
    except ValueError:
        raise AppError(message, field=field)


def member_ids(household_id):
    return {m["id"] for m in households.list_members(household_id)}


def member(household_id, user_id, field, message):
    if user_id not in member_ids(household_id):
        raise AppError(message, field=field)
    return user_id
