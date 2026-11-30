# 581-Project-3 — Roommate Manager

Repository for Group 12 of EECS 581 Project 3, Fall 2026.

A web app for running a shared household: split bills, track chores, keep a grocery list and share a house calendar.

**Live app: https://roommate-manager-gioc.onrender.com**

Log in with the demo account **`will@demo.test` / `password123`** to explore a household that already has data in it, or create your own account. The app runs on Render's free plan, so if nobody has used it for a while, the first page load can take up to a minute while the server wakes up.

## Group Members
Will Godderz

Jaydee Brown

Zackary Rhodes

Didier Carrillo

Aidan Bergeman

Ethan Gao

Lea Sulthana Syed

## What it does
- **Accounts:** register and log in with an email and password. Passwords are hashed and salted with bcrypt. Sessions use an httpOnly cookie, and an expired session sends you back to the login page with a note explaining why.
- **Households:** create a household and share its join code (e.g. `K7Q-2MX`). Roommates join with the code and see the same data.
- **Dashboard:** your balance and who you owe, this week's chores and events, the grocery list, recent expenses, and a count of overdue chores.
- **Money:** add, edit and delete expenses. Split them equally or by custom amounts. Balances are simplified into the fewest possible payments ("who owes whom"). You can record and undo settle-up payments, and the history is grouped by month.
- **Chores:** each chore has an assignee and a due date. Mark chores done, filter by roommate, and see them grouped as overdue, today, this week and later.
- **Groceries:** a shared list. Check items off as bought, clear the bought ones, and duplicates are blocked.
- **Calendar:** a five-week grid of guests, parties, quiet hours and other events, with chores shown alongside if you want them. Events can run overnight (e.g. quiet hours from 10 pm to 8 am).
- **Usability:** field-level validation messages, helpful empty states, a phone layout with a bottom tab bar, keyboard navigation (including a skip link), and text contrast that meets WCAG AA.

## Try it
Run `seed.py` (see [Demo data](#demo-data)), then log in as **`will@demo.test` / `password123`**. The same password works for `jaydee@`, `ethan@` and `lea@demo.test`, so you can see the same household from another roommate's side.

## Architecture
| Layer | Tech | Where |
|---|---|---|
| Presentation | SvelteKit (static SPA), plain CSS with design tokens | `frontend/` |
| Business | Python, FastAPI | `backend/app/api/` (routes), `backend/app/services/` (logic) |
| Data access | PostgreSQL via psycopg | `backend/app/data/`, `backend/schema.sql` |

```
browser ──JSON──▶ api/ (parse request) ──▶ services/ (rules, permissions, money math) ──▶ data/ (SQL) ──▶ Postgres
```

- Routes call services, and services call the data layer. Only `backend/app/data/` runs SQL, and services never import FastAPI.
- Every household request is scoped to the logged-in user's household, so one house can't read or change another house's data. The tests check this.
- Money is stored and calculated in integer cents. The split and balance math lives in `services/splits.py` as pure functions with their own unit tests.
- In production, FastAPI serves the built Svelte app and `/api` from a single URL.

### Project layout
```
frontend/src/routes/        pages: (auth) login/register/welcome, (app) dashboard/expenses/chores/groceries/calendar
frontend/src/lib/components reusable UI (Button, Input, Modal, WeekStrip, MonthGrid, forms…)
frontend/src/lib/styles     tokens.css (colors, type, spacing) + global.css
backend/app/api             FastAPI routes
backend/app/services        business rules and validation
backend/app/data            SQL
backend/tests               pytest (unit + API)
backend/seed.py             demo household
render.yaml                 Render blueprint (web service + Postgres)
```

## Run locally
You need Docker Desktop, Node 20+, and Python 3.12+.

```bash
# one-time setup
cp .env.example .env
cd backend && py -m venv .venv && .venv\Scripts\pip install -r requirements.txt   # macOS/Linux: python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
cd ../frontend && npm install
```

Every time (three terminals, from the repo root):

```bash
docker compose up -d db                                            # Postgres on :5432
cd backend && .venv\Scripts\python -m uvicorn app.main:app --reload    # API on http://localhost:8000
cd frontend && npm run dev                                         # app on http://localhost:5173
```

Open http://localhost:5173. Vite forwards `/api` requests to the backend. Tables are created automatically when the backend starts. Check http://localhost:5173/api/health, which should say `"database": "ok"`.

To try the production setup (one URL, like Render): `cd frontend && npm run build`, then restart the backend and open http://localhost:8000.

Tests: `cd backend && .venv\Scripts\python -m pytest`

### Demo data
`cd backend && .venv\Scripts\python seed.py` creates a household called "1420 Ohio St." with four roommates (`will@`, `jaydee@`, `ethan@` and `lea@demo.test`, password `password123`). It includes expenses, a payment, chores, groceries and events, all dated relative to today. You can run it again at any time: each run deletes only the `@demo.test` accounts and rebuilds them.

To seed the Render database, copy its **External Database URL** from the Render dashboard and run:
```bash
cd backend
set DATABASE_URL=<external url>      # PowerShell: $env:DATABASE_URL="<external url>"
.venv\Scripts\python seed.py
```

## Deploy
`render.yaml` defines the web service and the Postgres database. On Render, choose **New → Blueprint** and pick this repo. `main` auto-deploys after that.
