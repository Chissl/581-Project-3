"""
test_splits.py
Description: Unit tests for the split and balance math in app/services/splits.py.
             No database needed.
Authors: Group 12 (Will Godderz et al.)
Created: 2026-11-30
"""

import pytest

from app.services.errors import AppError
from app.services.splits import custom_split, equal_split, net_balances, parse_amount, simplify


# ---- parse_amount ----

@pytest.mark.parametrize(
    "raw, cents",
    [("12", 1200), ("12.5", 1250), ("12.50", 1250), ("$1,200.00", 120000), (" 0.01 ", 1), (8.25, 825)],
)
def test_parse_amount_valid(raw, cents):
    assert parse_amount(raw) == cents


@pytest.mark.parametrize("raw", ["", "abc", "0", "-5", "12.345", "100000.01"])
def test_parse_amount_rejects(raw):
    with pytest.raises(AppError) as err:
        parse_amount(raw)
    assert err.value.field == "amount"


# ---- equal_split ----

def test_equal_split_even():
    assert equal_split(900, [1, 2, 3]) == {1: 300, 2: 300, 3: 300}


def test_equal_split_leftover_pennies_go_to_first_ids():
    assert equal_split(1000, [3, 1, 2]) == {1: 334, 2: 333, 3: 333}


@pytest.mark.parametrize("total", [1, 2, 99, 1001, 240000, 9999999])
@pytest.mark.parametrize("people", [[1], [1, 2], [1, 2, 3], [5, 6, 7, 8, 9, 10, 11]])
def test_equal_split_always_sums_to_total(total, people):
    shares = equal_split(total, people)
    assert sum(shares.values()) == total
    assert max(shares.values()) - min(shares.values()) <= 1


def test_equal_split_ignores_duplicates():
    assert equal_split(100, [1, 1, 2]) == {1: 50, 2: 50}


def test_equal_split_needs_someone():
    with pytest.raises(AppError):
        equal_split(100, [])


# ---- net_balances ----

def expense(paid_by, cents, people):
    shares = equal_split(cents, people)
    return {
        "paid_by": paid_by,
        "amount_cents": cents,
        "splits": [{"user_id": u, "amount_cents": c} for u, c in shares.items()],
    }


def test_net_single_expense():
    # Will (1) pays $30 for himself, Jaydee (2) and Ethan (3)
    net = net_balances([expense(1, 3000, [1, 2, 3])], [])
    assert net == {1: 2000, 2: -1000, 3: -1000}


def test_net_always_sums_to_zero():
    exps = [expense(1, 3000, [1, 2, 3]), expense(2, 4501, [1, 2]), expense(3, 999, [1, 2, 3, 4])]
    pays = [{"from_user": 2, "to_user": 1, "amount_cents": 500}]
    assert sum(net_balances(exps, pays).values()) == 0


def test_payment_settles_debt():
    exps = [expense(1, 3000, [1, 2, 3])]
    pays = [{"from_user": 2, "to_user": 1, "amount_cents": 1000}]
    net = net_balances(exps, pays)
    assert net[2] == 0
    assert net[1] == 1000  # still owed by Ethan


def test_payer_not_in_split():
    # paying for something you don't share (e.g. a gift for two roommates)
    net = net_balances([expense(1, 2000, [2, 3])], [])
    assert net == {1: 2000, 2: -1000, 3: -1000}


# ---- simplify ----

def test_simplify_basic():
    assert simplify({1: 2000, 2: -1000, 3: -1000}) == [
        {"from": 2, "to": 1, "cents": 1000},
        {"from": 3, "to": 1, "cents": 1000},
    ]


def test_simplify_settled_house_has_no_transfers():
    assert simplify({1: 0, 2: 0}) == []


def test_simplify_chain_collapses():
    # 3 owes 2 and 2 owes 1 the same amount -> 3 can just pay 1
    assert simplify({1: 500, 2: 0, 3: -500}) == [{"from": 3, "to": 1, "cents": 500}]


def test_simplify_transfers_clear_every_balance():
    net = {1: 4200, 2: -1700, 3: 900, 4: -3150, 5: -250}
    after = dict(net)
    transfers = simplify(net)
    for t in transfers:
        after[t["from"]] += t["cents"]
        after[t["to"]] -= t["cents"]
    assert all(v == 0 for v in after.values())
    assert len(transfers) <= len(net) - 1  # never more than n-1 payments


# ---- custom_split ----

def test_custom_split_uneven():
    assert custom_split(8000, {1: "50", 2: "30.00"}) == {1: 5000, 2: 3000}


def test_custom_split_skips_blank_and_zero():
    assert custom_split(1000, {1: "10", 2: "", 3: "0"}) == {1: 1000}


@pytest.mark.parametrize("amounts, message", [
    ({1: "50", 2: "20"}, "$10.00 short"),
    ({1: "50", 2: "40"}, "$10.00 over"),
    ({1: "", 2: "0"}, "at least one"),
    ({1: "abc"}, "number"),
])
def test_custom_split_errors(amounts, message):
    with pytest.raises(AppError) as err:
        custom_split(8000, amounts)
    assert message in err.value.message
    assert err.value.field == "split_with"
