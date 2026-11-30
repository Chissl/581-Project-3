"""
expenses.py
Description: Business rules for shared expenses and settle-up payments: validation,
             household permission checks, and the balances summary.
Inputs: the logged-in user plus raw form values from the API layer
Outputs: plain dicts/lists ready to send as JSON
Authors: Group 12 (Will Godderz et al.)
Created: 2026-11-30
"""

from datetime import date, timedelta

from app.data import expenses as data
from app.data import households as house_data
from app.services import splits
from app.services.errors import AppError, NotFound
from app.services.households import require_household


def _member_ids(household_id):
    return {m["id"] for m in house_data.list_members(household_id)}


def _parse_date(raw, field):
    try:
        day = date.fromisoformat(str(raw or ""))
    except ValueError:
        raise AppError("Pick a date", field=field)
    if day > date.today() + timedelta(days=365):
        raise AppError("That date is more than a year away", field=field)
    return day


def _validate(household_id, description, amount, spent_on, paid_by, split_with):
    """Shared by create and update. Returns cleaned values ready for the data layer."""
    description = (description or "").strip()
    if not description:
        raise AppError("Say what it was for", field="description")
    if len(description) > 80:
        raise AppError("Keep the description under 80 characters", field="description")

    cents = splits.parse_amount(amount)
    day = _parse_date(spent_on, "spent_on")

    members = _member_ids(household_id)
    if paid_by not in members:
        raise AppError("Pick who paid", field="paid_by")
    people = set(split_with or [])
    if not people:
        raise AppError("Pick at least one person to split with", field="split_with")
    if not people <= members:
        raise AppError("You can only split with people in your household", field="split_with")

    return description, cents, day, splits.equal_split(cents, people)


def _own_expense(user, expense_id):
    """Fetch an expense, making sure it belongs to the user's household."""
    household_id = require_household(user)
    expense = data.get(expense_id)
    if not expense or expense["household_id"] != household_id:
        raise NotFound("That expense doesn't exist")
    return household_id, expense


def create(user, description, amount, spent_on, paid_by, split_with):
    household_id = require_household(user)
    desc, cents, day, shares = _validate(household_id, description, amount, spent_on, paid_by, split_with)
    return data.create(household_id, paid_by, desc, cents, day, shares)


def update(user, expense_id, description, amount, spent_on, paid_by, split_with):
    household_id, _ = _own_expense(user, expense_id)
    desc, cents, day, shares = _validate(household_id, description, amount, spent_on, paid_by, split_with)
    data.update(expense_id, paid_by, desc, cents, day, shares)


def delete(user, expense_id):
    _own_expense(user, expense_id)
    data.delete(expense_id)


def record_payment(user, from_user, to_user, amount, paid_on=None):
    household_id = require_household(user)
    members = _member_ids(household_id)
    if from_user not in members or to_user not in members:
        raise AppError("Both people need to be in your household", field="to_user")
    if from_user == to_user:
        raise AppError("Pick someone other than the payer", field="to_user")
    cents = splits.parse_amount(amount)
    day = _parse_date(paid_on, "paid_on") if paid_on else date.today()
    return data.create_payment(household_id, from_user, to_user, cents, day)


def delete_payment(user, payment_id):
    household_id = require_household(user)
    payment = data.get_payment(payment_id)
    if not payment or payment["household_id"] != household_id:
        raise NotFound("That payment doesn't exist")
    data.delete_payment(payment_id)


def overview(user):
    """Everything the Money page needs in one call: history, balances, transfers."""
    household_id = require_household(user)
    expense_rows = data.list_for_household(household_id)
    payment_rows = data.list_payments(household_id)

    net = splits.net_balances(expense_rows, payment_rows)
    for uid in _member_ids(household_id):
        net.setdefault(uid, 0)

    return {
        "expenses": [{k: v for k, v in e.items() if k != "household_id"} for e in expense_rows],
        "payments": payment_rows,
        "balances": [{"user_id": uid, "cents": c} for uid, c in sorted(net.items())],
        "transfers": splits.simplify(net),
        "my_balance": net.get(user["id"], 0),
    }
