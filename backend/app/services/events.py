"""
events.py
Description: Business rules for house calendar events (guests, parties, quiet
             hours, other). An end time earlier than the start means the event
             runs past midnight, e.g. quiet hours 10 pm to 8 am.
Inputs: date "YYYY-MM-DD", start "HH:MM", optional end "HH:MM"
Outputs: event dicts with starts_at / ends_at as "YYYY-MM-DDTHH:MM"
Authors: Group 12 (Will Godderz et al.)
Created: 2026-11-30
"""

from datetime import datetime, timedelta

from app.data import events as data
from app.services.errors import AppError, NotFound
from app.services.households import require_household
from app.services import validation as check

KINDS = ("guest", "party", "quiet", "other")


def build_times(day_raw, start_raw, end_raw):
    """Combine the form's date + times into start/end datetimes (end may be None)."""
    day = check.day(day_raw, "date")
    start = datetime.combine(day, check.clock(start_raw, "start", "Pick a start time"))
    if not end_raw:
        return start, None
    end = datetime.combine(day, check.clock(end_raw, "end", "End time looks wrong"))
    if end == start:
        raise AppError("End time should be different from the start", field="end")
    if end < start:
        end += timedelta(days=1)  # overnight, like quiet hours
    return start, end


def _clean(title, kind, day_raw, start_raw, end_raw):
    title = check.text(title, "title", "Give the event a name")
    if kind not in KINDS:
        raise AppError("Pick a type of event", field="kind")
    start, end = build_times(day_raw, start_raw, end_raw)
    fmt = "%Y-%m-%dT%H:%M"
    return title, kind, start.strftime(fmt), end.strftime(fmt) if end else None


def _own(user, event_id):
    household_id = require_household(user)
    event = data.get(event_id)
    if not event or event["household_id"] != household_id:
        raise NotFound("That event doesn't exist")


def list_all(user):
    household_id = require_household(user)
    return [{k: v for k, v in e.items() if k != "household_id"} for e in data.list_for_household(household_id)]


def create(user, title, kind, day_raw, start_raw, end_raw):
    household_id = require_household(user)
    title, kind, start, end = _clean(title, kind, day_raw, start_raw, end_raw)
    return data.create(household_id, title, kind, start, end, user["id"])


def update(user, event_id, title, kind, day_raw, start_raw, end_raw):
    _own(user, event_id)
    data.update(event_id, *_clean(title, kind, day_raw, start_raw, end_raw))


def delete(user, event_id):
    _own(user, event_id)
    data.delete(event_id)
