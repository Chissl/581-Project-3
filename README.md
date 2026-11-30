# 581-Project-3 — Roommate Manager

Repository for Group 12 of EECS 581 Project 3, Fall 2026.

A web app for running a shared household: split bills, track chores, keep a grocery list and share a house calendar.

## Group Members
Will Godderz

Jaydee Brown

Zackary Rhodes

Didier Carrillo

Aidan Bergeman

Ethan Gao

Lea Sulthana Syed

## Architecture
| Layer | Tech | Where |
|---|---|---|
| Presentation | SvelteKit (static SPA) | `frontend/` |
| Business | Python, FastAPI | `backend/app/api/` (routes), `backend/app/services/` (logic) |
| Data access | PostgreSQL via psycopg | `backend/app/data/`, `backend/schema.sql` |

Routes call services, services call the data layer. Only `backend/app/data/` runs SQL.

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

## Deploy
`render.yaml` defines the web service and the Postgres database. On Render, choose **New → Blueprint** and pick this repo. `main` auto-deploys after that.
