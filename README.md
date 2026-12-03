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

### How a request flows (and where the rules are called)
Every API route reads the request and calls **one** service function. The service applies the rules, then calls the data layer. The example below adds an expense:

```
browser ──POST /api/expenses──▶ api/expenses.py                 route: read the JSON body
                                   │ 1. Depends(current_user)  → services/auth.current_user     logged in?
                                   │ 2. expenses.create(...)   → services/expenses.py           the rules
                                   ▼
                              services/expenses.py
                                   ├─ require_household(user)  → services/households.py         which house? (privacy gate)
                                   ├─ check.text / check.day   → services/validation.py         input checks
                                   ├─ splits.parse_amount / equal_split / custom_split → services/splits.py   money math
                                   └─ data.create(...)         → data/expenses.py               SQL, in one transaction
```

1. **Login check first.** Each protected route has `user=Depends(current_user)` in its signature, so FastAPI runs [`api/deps.py`](backend/app/api/deps.py) before the route body. It reads the session cookie and calls `services/auth.current_user`. Without a valid session the request stops with a 401.
2. **The route calls a service.** [`api/auth.py`](backend/app/api/auth.py), [`api/households.py`](backend/app/api/households.py), [`api/expenses.py`](backend/app/api/expenses.py) and [`api/household_items.py`](backend/app/api/household_items.py) (chores, groceries, events) contain no rules. Each route reads the request, calls one service function and returns its result.
3. **The service applies the shared rules.**
   - `require_household(user)` in [`services/households.py`](backend/app/services/households.py) runs first in nearly every service function. Every query is then limited to that household's id. That is what keeps each household's data private.
   - [`services/validation.py`](backend/app/services/validation.py) holds the shared checks for text, dates, times and "is this person in the house".
   - [`services/splits.py`](backend/app/services/splits.py) holds the money math: parsing amounts, equal and custom splits, balances and simplified debts.
4. **The data layer runs the SQL** ([`backend/app/data/`](backend/app/data)).
5. **Errors.** When a rule fails, the service raises `AppError("message", field="amount")`. [`main.py`](backend/app/main.py) turns that into `{"error": ..., "field": ...}`, and the form shows the message under the right input.

[`seed.py`](backend/seed.py) also calls the services directly, so the demo data passes the same rules as real data. [`tests/test_splits.py`](backend/tests/test_splits.py) tests the money math on its own, with no database. The other test files go through the API the way a browser does.

### Accounts, login and households
- **Register** (`POST /api/auth/register`): the email, name and password (at least 8 characters) are checked. The password is hashed **and salted with bcrypt**, so only the hash is stored in `users.password_hash`.
- **Sessions:** registering or logging in creates a random token (`secrets.token_urlsafe(32)`) stored in `sessions` with a 30-day expiry. It is sent back as an **httpOnly cookie** named `rm_session`, so page scripts can't read it. The browser sends it automatically on every later request.
- **Log in** (`POST /api/auth/login`): the password is checked against the bcrypt hash. A wrong email and a wrong password get the same message, so the app doesn't reveal which emails have accounts.
- **Log out** (`POST /api/auth/logout`): deletes the session row and clears the cookie.
- **Create a household** (`POST /api/households`): generates a readable join code such as `K7Q-2MX`, with no easily confused characters like 0/O or 1/I. The household and your membership are saved in one transaction.
- **Join a household** (`POST /api/households/join`): the code is tidied up first (`k7q 2mx` works too), then you are added to `household_members`. A user belongs to one household at a time.
- **Frontend:**
  - [`session.svelte.js`](frontend/src/lib/session.svelte.js) loads the current user and household from `/api/auth/me` and `/api/households/me`.
  - The `(app)` layout sends you to `/login` if you are logged out, or to `/welcome` if you have no household yet.
  - If a session expires while you're using the app, [`api.js`](frontend/src/lib/api.js) sends you to the login page with a note explaining why.

### How the Render pieces connect
- **`roommate-manager` (web service).** On each push to `main`, Render runs the build: `npm ci && npm run build` turns the Svelte app into static files in `frontend/build`, then `pip install` installs the Python packages. It then starts `uvicorn app.main:app`. That one process serves the website at `/` and the JSON API at `/api`.
- **`roommate-db` (Postgres).** Render passes its connection string to the web service as `DATABASE_URL`. On startup the backend runs `schema.sql`, which only creates tables that are missing, so a new database sets itself up.
- **Other environment variables:** `SESSION_SECRET` is generated by Render. `COOKIE_SECURE=true` makes the login cookie travel only over HTTPS. Locally, the same variables come from `.env`.

## Database schema
Defined in [`backend/schema.sql`](backend/schema.sql). Money is always **integer cents** (`2400` means $24.00).

**Tables at a glance**
| Table | One row per | Used for |
|---|---|---|
| users | account | logging in, names on everything |
| sessions | logged-in browser | remembering who is logged in (cookie token) |
| households | household | the shared space and its join code |
| household_members | person in a household | who lives where |
| expenses | shared purchase | what was bought, how much, who paid |
| expense_splits | person's share of an expense | who owes what for each expense |
| payments | settle-up payment | clearing balances between roommates |
| chores | chore | assignee, due date, done or not |
| grocery_items | grocery list item | the shared shopping list |
| events | calendar event | guests, parties, quiet hours, other |

**Relationships**
| Table | Column | Points to | Relationship | When the parent is deleted |
|---|---|---|---|---|
| sessions | user_id | users.id | a user has many sessions | sessions are deleted |
| household_members | household_id | households.id | a household has many members | memberships are deleted |
| household_members | user_id | users.id | a user can be a member | memberships are deleted |
| expenses | household_id | households.id | a household has many expenses | expenses are deleted |
| expenses | paid_by | users.id | the person who paid | not allowed while the expense exists |
| expense_splits | expense_id | expenses.id | an expense has many shares | shares are deleted |
| expense_splits | user_id | users.id | the person who owes the share | not allowed while the share exists |
| payments | household_id | households.id | a household has many payments | payments are deleted |
| payments | from_user / to_user | users.id | the payer and the receiver | not allowed while the payment exists |
| chores | household_id | households.id | a household has many chores | chores are deleted |
| chores | assignee_id | users.id | the person doing it | set to empty |
| grocery_items | household_id | households.id | a household has many items | items are deleted |
| grocery_items | added_by | users.id | who added it | set to empty |
| events | household_id | households.id | a household has many events | events are deleted |
| events | created_by | users.id | who created it | set to empty |

Deleting a household deletes everything that belongs to it.

**users**: one row per account
| Column | Type | Notes |
|---|---|---|
| id | serial | primary key |
| email | text | unique, stored lowercase |
| name | text | display name |
| password_hash | text | bcrypt hash (salted); never the plain password |
| created_at | timestamptz | defaults to now |

**sessions**: one row per logged-in browser
| Column | Type | Notes |
|---|---|---|
| token | text | primary key; the value of the `rm_session` cookie |
| user_id | integer | → users.id, deleted along with the user |
| expires_at | timestamptz | 30 days after login |

**households**
| Column | Type | Notes |
|---|---|---|
| id | serial | primary key |
| name | text | e.g. "1420 Ohio St." |
| join_code | text | unique, e.g. `K7Q-2MX` |
| created_at | timestamptz | defaults to now |

**household_members**: which users live in which household
| Column | Type | Notes |
|---|---|---|
| household_id | integer | → households.id |
| user_id | integer | → users.id |
| joined_at | timestamptz | used to list members in join order |
| | | primary key is (household_id, user_id) |

**expenses**: a shared purchase
| Column | Type | Notes |
|---|---|---|
| id | serial | primary key |
| household_id | integer | → households.id |
| paid_by | integer | → users.id, who paid |
| description | text | e.g. "Costco run" |
| amount_cents | integer | must be > 0 |
| spent_on | date | when it was bought |
| created_at | timestamptz | defaults to now |

**expense_splits**: how much of each expense each person owes
| Column | Type | Notes |
|---|---|---|
| expense_id | integer | → expenses.id, deleted with the expense |
| user_id | integer | → users.id |
| amount_cents | integer | that person's share; all shares add up to the expense total |
| | | primary key is (expense_id, user_id) |

**payments**: settle-up payments between roommates
| Column | Type | Notes |
|---|---|---|
| id | serial | primary key |
| household_id | integer | → households.id |
| from_user | integer | → users.id, who paid |
| to_user | integer | → users.id, who received |
| amount_cents | integer | must be > 0 |
| paid_on | date | defaults to today |
| created_at | timestamptz | defaults to now |

**chores**
| Column | Type | Notes |
|---|---|---|
| id | serial | primary key |
| household_id | integer | → households.id |
| title | text | e.g. "Take out trash" |
| assignee_id | integer | → users.id, who is doing it |
| due_on | date | due date |
| done_at | timestamptz | empty until marked done |
| created_at | timestamptz | defaults to now |

**grocery_items**
| Column | Type | Notes |
|---|---|---|
| id | serial | primary key |
| household_id | integer | → households.id |
| name | text | e.g. "Oat milk" |
| added_by | integer | → users.id |
| bought | boolean | false until checked off |
| created_at | timestamptz | defaults to now |

**events**: the house calendar
| Column | Type | Notes |
|---|---|---|
| id | serial | primary key |
| household_id | integer | → households.id |
| title | text | e.g. "Finals quiet hours" |
| kind | text | one of `guest`, `party`, `quiet`, `other` |
| starts_at | timestamptz | start date and time |
| ends_at | timestamptz | optional; an end before the start means the event runs overnight |
| created_by | integer | → users.id |
| created_at | timestamptz | defaults to now |

**How balances come from these tables**
| Part of your balance | Comes from | Effect |
|---|---|---|
| What you paid for the house | `expenses.amount_cents` where `paid_by` is you | adds to your balance |
| Your share of each expense | `expense_splits.amount_cents` where `user_id` is you | subtracts from it |
| Settle-up payments you sent | `payments.amount_cents` where `from_user` is you | adds to it |
| Settle-up payments you received | `payments.amount_cents` where `to_user` is you | subtracts from it |

A positive balance means the house owes you, and a negative one means you owe. The app works this out for everyone, then `splits.simplify` reduces it to the fewest "who owes whom" payments.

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
