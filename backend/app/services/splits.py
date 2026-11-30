"""
splits.py
Description: The money math, kept as plain functions (no database) so it's easy
             to test. Everything is integer cents — never floats.
Inputs/outputs:
  parse_amount("12.50")                 -> 1250
  equal_split(1000, [1, 2, 3])          -> {1: 334, 2: 333, 3: 333}
  net_balances(expenses, payments)      -> {user_id: cents}  (+ means they're owed)
  simplify(net)                         -> [{"from": id, "to": id, "cents": n}, ...]
Authors: Group 12 (Will Godderz et al.)
Created: 2026-11-30
"""

from decimal import Decimal, InvalidOperation

from app.services.errors import AppError

MAX_CENTS = 10_000_000  # $100,000 — anything bigger is almost certainly a typo


def parse_amount(raw, field="amount"):
    """Turn user input like '12', '12.5', '$1,200.00' into cents."""
    text = str(raw or "").strip().replace("$", "").replace(",", "")
    if not text:
        raise AppError("Enter an amount", field=field)
    try:
        value = Decimal(text)
    except InvalidOperation:
        raise AppError("Amount should be a number like 12.50", field=field)
    if value.as_tuple().exponent < -2:
        raise AppError("Use at most two decimal places", field=field)
    cents = int(value * 100)
    if cents <= 0:
        raise AppError("Amount must be more than $0", field=field)
    if cents > MAX_CENTS:
        raise AppError("That's over $100,000. Double-check the amount", field=field)
    return cents


def equal_split(total_cents, user_ids):
    """Split evenly. Leftover pennies go one each to the first people (by id),
    so the shares always add up to exactly the total."""
    ids = sorted(set(user_ids))
    if not ids:
        raise AppError("Pick at least one person to split with", field="split_with")
    base, extra = divmod(total_cents, len(ids))
    return {uid: base + (1 if i < extra else 0) for i, uid in enumerate(ids)}


def custom_split(total_cents, amounts):
    """Uneven split, e.g. {1: "50", 2: "30"} for an $80 bill. Blank or 0 means that
    person isn't in on it. The shares must add up to the total exactly."""
    shares = {}
    for uid, raw in (amounts or {}).items():
        text = str(raw or "").strip().replace("$", "")
        if text in ("", "0", "0.0", "0.00"):
            continue
        shares[int(uid)] = parse_amount(text, field="split_with")
    if not shares:
        raise AppError("Enter at least one person's share", field="split_with")
    diff = sum(shares.values()) - total_cents
    if diff:
        word = "over" if diff > 0 else "short"
        raise AppError(f"Shares are ${abs(diff) / 100:.2f} {word} the total", field="split_with")
    return shares


def net_balances(expenses, payments):
    """
    expenses: [{"paid_by": id, "amount_cents": n, "splits": [{"user_id", "amount_cents"}]}]
    payments: [{"from_user": id, "to_user": id, "amount_cents": n}]
    A positive result means the house owes that person; negative means they owe.
    """
    net = {}
    for e in expenses:
        net[e["paid_by"]] = net.get(e["paid_by"], 0) + e["amount_cents"]
        for s in e["splits"]:
            net[s["user_id"]] = net.get(s["user_id"], 0) - s["amount_cents"]
    for p in payments:
        # paying someone back raises your balance and lowers theirs
        net[p["from_user"]] = net.get(p["from_user"], 0) + p["amount_cents"]
        net[p["to_user"]] = net.get(p["to_user"], 0) - p["amount_cents"]
    return net


def simplify(net):
    """Turn balances into a short list of who-pays-whom. Greedy: the biggest debtor
    pays the biggest creditor until one of them is square, then repeat."""
    debtors = sorted(([uid, -c] for uid, c in net.items() if c < 0), key=lambda x: (-x[1], x[0]))
    creditors = sorted(([uid, c] for uid, c in net.items() if c > 0), key=lambda x: (-x[1], x[0]))
    transfers = []
    i = j = 0
    while i < len(debtors) and j < len(creditors):
        amount = min(debtors[i][1], creditors[j][1])
        transfers.append({"from": debtors[i][0], "to": creditors[j][0], "cents": amount})
        debtors[i][1] -= amount
        creditors[j][1] -= amount
        if debtors[i][1] == 0:
            i += 1
        if creditors[j][1] == 0:
            j += 1
    return transfers
