"""
expenses.py
Description: SQL for expenses, their per-person splits, and settle-up payments.
Outputs: rows as dicts; expenses include a "splits" list of {user_id, amount_cents}
Authors: Group 12 (Will Godderz et al.)
Created: 2026-11-30
"""

from app.data.db import pool

# one row per expense with its splits rolled up into a JSON list
EXPENSE_SELECT = """
    SELECT e.id, e.household_id, e.paid_by, e.description, e.amount_cents, e.spent_on,
           json_agg(json_build_object('user_id', s.user_id, 'amount_cents', s.amount_cents)
                    ORDER BY s.user_id) AS splits
    FROM expenses e
    JOIN expense_splits s ON s.expense_id = e.id
"""


def _insert_splits(conn, expense_id, splits):
    for user_id, cents in splits.items():
        conn.execute(
            "INSERT INTO expense_splits (expense_id, user_id, amount_cents) VALUES (%s, %s, %s)",
            (expense_id, user_id, cents),
        )


def create(household_id, paid_by, description, amount_cents, spent_on, splits):
    with pool.connection() as conn:
        with conn.transaction():
            row = conn.execute(
                "INSERT INTO expenses (household_id, paid_by, description, amount_cents, spent_on)"
                " VALUES (%s, %s, %s, %s, %s) RETURNING id",
                (household_id, paid_by, description, amount_cents, spent_on),
            ).fetchone()
            _insert_splits(conn, row["id"], splits)
            return row["id"]


def update(expense_id, paid_by, description, amount_cents, spent_on, splits):
    with pool.connection() as conn:
        with conn.transaction():
            conn.execute(
                "UPDATE expenses SET paid_by = %s, description = %s, amount_cents = %s,"
                " spent_on = %s WHERE id = %s",
                (paid_by, description, amount_cents, spent_on, expense_id),
            )
            conn.execute("DELETE FROM expense_splits WHERE expense_id = %s", (expense_id,))
            _insert_splits(conn, expense_id, splits)


def get(expense_id):
    with pool.connection() as conn:
        return conn.execute(
            EXPENSE_SELECT + " WHERE e.id = %s GROUP BY e.id", (expense_id,)
        ).fetchone()


def list_for_household(household_id):
    with pool.connection() as conn:
        return conn.execute(
            EXPENSE_SELECT
            + " WHERE e.household_id = %s GROUP BY e.id ORDER BY e.spent_on DESC, e.id DESC",
            (household_id,),
        ).fetchall()


def delete(expense_id):
    with pool.connection() as conn:
        conn.execute("DELETE FROM expenses WHERE id = %s", (expense_id,))


def create_payment(household_id, from_user, to_user, amount_cents, paid_on):
    with pool.connection() as conn:
        return conn.execute(
            "INSERT INTO payments (household_id, from_user, to_user, amount_cents, paid_on)"
            " VALUES (%s, %s, %s, %s, %s) RETURNING id",
            (household_id, from_user, to_user, amount_cents, paid_on),
        ).fetchone()["id"]


def get_payment(payment_id):
    with pool.connection() as conn:
        return conn.execute(
            "SELECT id, household_id, from_user, to_user, amount_cents, paid_on"
            " FROM payments WHERE id = %s",
            (payment_id,),
        ).fetchone()


def list_payments(household_id):
    with pool.connection() as conn:
        return conn.execute(
            "SELECT id, from_user, to_user, amount_cents, paid_on FROM payments"
            " WHERE household_id = %s ORDER BY paid_on DESC, id DESC",
            (household_id,),
        ).fetchall()


def delete_payment(payment_id):
    with pool.connection() as conn:
        conn.execute("DELETE FROM payments WHERE id = %s", (payment_id,))
