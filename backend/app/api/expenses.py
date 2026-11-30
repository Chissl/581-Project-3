"""
expenses.py
Description: /api/expenses and /api/payments routes.
Inputs: JSON like {description, amount: "12.50", spent_on: "2026-11-30",
        paid_by: 3, split_with: [1, 3, 4]}
Outputs: GET /api/expenses -> {expenses, payments, balances, transfers, my_balance}
Authors: Group 12 (Will Godderz et al.)
Created: 2026-11-30
"""

from typing import Optional

from fastapi import APIRouter, Depends
from pydantic import BaseModel

from app.api.deps import current_user
from app.services import expenses

router = APIRouter()


class ExpenseBody(BaseModel):
    description: str = ""
    amount: str = ""
    spent_on: str = ""
    paid_by: Optional[int] = None
    split_with: list[int] = []
    # custom split: {user_id: "12.50"}; when present it replaces the equal split
    custom: Optional[dict[int, str]] = None


class PaymentBody(BaseModel):
    from_user: Optional[int] = None
    to_user: Optional[int] = None
    amount: str = ""
    paid_on: Optional[str] = None


@router.get("/expenses")
def overview(user=Depends(current_user)):
    return expenses.overview(user)


@router.post("/expenses", status_code=201)
def create(body: ExpenseBody, user=Depends(current_user)):
    new_id = expenses.create(
        user, body.description, body.amount, body.spent_on, body.paid_by, body.split_with, body.custom
    )
    return {"id": new_id}


@router.put("/expenses/{expense_id}")
def update(expense_id: int, body: ExpenseBody, user=Depends(current_user)):
    expenses.update(
        user, expense_id, body.description, body.amount, body.spent_on, body.paid_by, body.split_with, body.custom
    )
    return {"ok": True}


@router.delete("/expenses/{expense_id}")
def delete(expense_id: int, user=Depends(current_user)):
    expenses.delete(user, expense_id)
    return {"ok": True}


@router.post("/payments", status_code=201)
def pay(body: PaymentBody, user=Depends(current_user)):
    # default to "I paid someone" when the UI doesn't say who sent it
    sender = body.from_user if body.from_user is not None else user["id"]
    new_id = expenses.record_payment(user, sender, body.to_user, body.amount, body.paid_on)
    return {"id": new_id}


@router.delete("/payments/{payment_id}")
def delete_payment(payment_id: int, user=Depends(current_user)):
    expenses.delete_payment(user, payment_id)
    return {"ok": True}
