# Helpdesk Tracker

[![tests](https://github.com/lthompson0924/helpdesk-tracker/actions/workflows/tests.yml/badge.svg)](https://github.com/lthompson0924/helpdesk-tracker/actions/workflows/tests.yml)

**Live demo:** https://helpdesk-tracker-production-7ad7a564.up.railway.app

A full-stack IT helpdesk ticketing system with a REST API, user accounts, and automated tests, built to model the ticket workflow I support in my day-to-day IT role.

![Helpdesk Tracker screenshot](docs/screenshot.png)

## Features

- Create, update, close, reopen, and delete tickets
- Search tickets by text and filter by status
- Priority levels (low / medium / high) with high-priority tickets highlighted
- User registration and login with hashed passwords and session tokens
- Read access for everyone; only logged-in users can create or change tickets
- Stats endpoint: tickets by status, by category, and average days to close

## Tech Stacks

- **Backend:** Python, FastAPI, Pydantic
- **Database:** SQLite (schema with CHECK constraints and foreign keys)
- **Frontend:** HTML, vanilla JavaScript (Fetch API)
- **Security:** scrypt password hashing, token-based sessions, parameterized SQL, XSS-safe rendering
- **Testing & CI:** pytest, FastAPI TestClient, GitHub Actions
- **Deployment:** Docker, Railway (persistent volume for SQLite)

## Getting started

Requires Python 3.11 or newer.

```bash
git clone https://github.com/lthompson0924/helpdesk-tracker.git
cd helpdesk-tracker
python -m venv .venv
# Windows:          .venv\Scripts\activate
# Mac / Linux:      source .venv/bin/activate
pip install -r requirements.txt
python seed.py             # optional: adds 50 sample tickets
uvicorn app.main:app --reload
```


Then open http://127.0.0.1:8000 for the app, or http://127.0.0.1:8000/docs for interactive API docs


## API endpoints

| Method | Endpoint | Login required | Description |
|---|---|---|---|
| POST | `/api/register` | No | Create an account, returns a token |
| POST | `/api/login` | No | Log in, returns a token |
| GET | `/api/tickets` | No | List tickets (`?status=` and `?q=` filters) |
| GET | `/api/tickets/{id}` | No | Get one ticket |
| POST | `/api/tickets` | Yes | Create a ticket |
| PATCH | `/api/tickets/{id}` | Yes | Update fields; closing sets `closed_at` |
| DELETE | `/api/tickets/{id}` | Yes | Delete a ticket |
| GET | `/api/stats`  No | Ticket counts and average days to close |

## Testing

```bash
pytest -q
```

8 automated tests cover:
- Creating and listing tickets
- Login required for write actions (401)
- Input validation (422 for invalid titles and statuses)
- Closing a ticket sets `closed_at`
- Duplicate email registration (409)
- Missing tickets return 404
- Text search and status filtering

Every push runs the full suite in a clean environment through GitHub Actions. Each test gets its own temporary database.

## Design decisions

- **Parameterized queries everywhere** to prevent SQL injection
- **`textContent` instead of `innerHTML`** in the frontend to prevent cross-site scripting
- **Same error for unknown email and wrong password** so the login doesn't reveal which accounts exist
- **Database-level constraints** so invalid priorities or statuses can't be saved, even outside the API

## What I'd improve next

- Move from SQLite to PostgreSQL for multi-user production use
- Add roles (admins vs. requester)
- Add rate limiting to the login endpoint
- Export tickets to CSV
- Deploy with Docker to a cloud host