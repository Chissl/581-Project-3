"""
household_items.py
Description: /api/chores, /api/groceries and /api/events routes. Each route just
             unpacks the request and hands off to the matching service.
Authors: Group 12 (Will Godderz et al.)
Created: 2026-11-30
"""

from typing import Optional

from fastapi import APIRouter, Depends
from pydantic import BaseModel

from app.api.deps import current_user
from app.services import chores, events, groceries

router = APIRouter()


class ChoreBody(BaseModel):
    title: str = ""
    assignee_id: Optional[int] = None
    due_on: str = ""


class DoneBody(BaseModel):
    done: bool = True


class GroceryBody(BaseModel):
    name: str = ""


class BoughtBody(BaseModel):
    bought: bool = True


class EventBody(BaseModel):
    title: str = ""
    kind: str = ""
    date: str = ""
    start: str = ""
    end: Optional[str] = None


# ---- chores ----

@router.get("/chores")
def list_chores(user=Depends(current_user)):
    return {"chores": chores.list_all(user)}


@router.post("/chores", status_code=201)
def create_chore(body: ChoreBody, user=Depends(current_user)):
    return {"id": chores.create(user, body.title, body.assignee_id, body.due_on)}


@router.put("/chores/{chore_id}")
def update_chore(chore_id: int, body: ChoreBody, user=Depends(current_user)):
    chores.update(user, chore_id, body.title, body.assignee_id, body.due_on)
    return {"ok": True}


@router.post("/chores/{chore_id}/done")
def mark_chore(chore_id: int, body: DoneBody, user=Depends(current_user)):
    chores.set_done(user, chore_id, body.done)
    return {"ok": True}


@router.delete("/chores/{chore_id}")
def delete_chore(chore_id: int, user=Depends(current_user)):
    chores.delete(user, chore_id)
    return {"ok": True}


# ---- groceries ----

@router.get("/groceries")
def list_groceries(user=Depends(current_user)):
    return {"items": groceries.list_all(user)}


@router.post("/groceries", status_code=201)
def add_grocery(body: GroceryBody, user=Depends(current_user)):
    return {"id": groceries.add(user, body.name)}


@router.post("/groceries/{item_id}/bought")
def mark_grocery(item_id: int, body: BoughtBody, user=Depends(current_user)):
    groceries.set_bought(user, item_id, body.bought)
    return {"ok": True}


@router.delete("/groceries/bought")
def clear_bought(user=Depends(current_user)):
    groceries.clear_bought(user)
    return {"ok": True}


@router.delete("/groceries/{item_id}")
def delete_grocery(item_id: int, user=Depends(current_user)):
    groceries.delete(user, item_id)
    return {"ok": True}


# ---- events ----

@router.get("/events")
def list_events(user=Depends(current_user)):
    return {"events": events.list_all(user)}


@router.post("/events", status_code=201)
def create_event(body: EventBody, user=Depends(current_user)):
    return {"id": events.create(user, body.title, body.kind, body.date, body.start, body.end)}


@router.put("/events/{event_id}")
def update_event(event_id: int, body: EventBody, user=Depends(current_user)):
    events.update(user, event_id, body.title, body.kind, body.date, body.start, body.end)
    return {"ok": True}


@router.delete("/events/{event_id}")
def delete_event(event_id: int, user=Depends(current_user)):
    events.delete(user, event_id)
    return {"ok": True}
