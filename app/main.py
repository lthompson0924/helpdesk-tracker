from contextlib import asynccontextmanager
from pathlib import Path
from typing import Literal, Optional

from fastapi import Depends, FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from app.db import get_conn, init_db

import sqlite3
from app.auth import current_user, hash_password, new_session, verify_password


@asynccontextmanager
async def lifespan(app):
    init_db()
    yield


app = FastAPI(title="Helpdesk Tracker", lifespan=lifespan)


Priority = Literal["low", "medium", "high"]
Status = Literal["open", "in_progress", "closed"]


class TicketIn(BaseModel):
    title: str = Field(min_length=3, max_length=120)
    description: str = ""
    category: str = "general"
    priority: Priority = "medium"


class TicketUpdate(BaseModel):
    title: Optional[str] = Field(default=None, min_length=3, max_length=120)
    description: Optional[str] = None
    category: Optional[str] = None
    priority: Optional[Priority] = None
    status: Optional[Status] = None


@app.get("/api/tickets")
def list_tickets(status: Optional[Status] = None, q: Optional[str] = None):
    sql = "SELECT * FROM tickets WHERE 1=1"
    params = []
    if status:
        sql += " AND status = ?"
        params.append(status)
    if q:
        sql += " AND (title LIKE ? OR description LIKE ?)"
        params += [f"%{q}%", f"%{q}%"]
    sql += " ORDER BY created_at DESC, id DESC"
    with get_conn() as conn:
        return [dict(r) for r in conn.execute(sql, params)]


def fetch_ticket(conn, ticket_id):
    row = conn.execute("SELECT * FROM tickets WHERE id = ?", (ticket_id,)).fetchone()
    if row is None:
        raise HTTPException(404, "Ticket not found")
    return dict(row)


@app.post("/api/tickets", status_code=201)
def create_ticket(t: TicketIn, user: dict = Depends(current_user)):
    with get_conn() as conn:
        cur = conn.execute(
            "INSERT INTO tickets (title, description, category, priority, created_by) VALUES (?, ?, ?, ?, ?)",
            (t.title, t.description, t.category, t.priority, user["id"]),
        )
        return fetch_ticket(conn, cur.lastrowid)


@app.get("/api/tickets/{ticket_id}")
def get_ticket(ticket_id: int):
    with get_conn() as conn:
        return fetch_ticket(conn, ticket_id)


@app.patch("/api/tickets/{ticket_id}")
def update_ticket(ticket_id: int, changes: TicketUpdate, user: dict = Depends(current_user)):
    data = changes.model_dump(exclude_unset=True)
    if not data:
        raise HTTPException(400, "Nothing to update")
    # column names come from the model above, never from the user
    sets = ", ".join(f"{col} = ?" for col in data)
    if data.get("status") == "closed":
        sets += ", closed_at = CURRENT_TIMESTAMP"
    elif "status" in data:
        sets += ", closed_at = NULL"
    with get_conn() as conn:
        fetch_ticket(conn, ticket_id) # 404 if missing
        conn.execute(f"UPDATE tickets SET {sets} WHERE id = ?", (*data.values(), ticket_id))
        return fetch_ticket(conn, ticket_id)


@app.delete("/api/tickets/{ticket_id}", status_code=204)
def delete_ticket(ticket_id: int, user: dict = Depends(current_user)):
    with get_conn() as conn:
        fetch_ticket(conn, ticket_id)
        conn.execute("DELETE FROM tickets WHERE id = ?", (ticket_id,))


@app.get("/api/stats")
def stats():
    with get_conn() as conn:
        by_status = {r["status"]: r["n"] for r in conn.execute(
            "SELECT status, COUNT(*) AS n FROM tickets GROUP BY status")}
        by_category = [dict(r) for r in conn.execute(
            "SELECT category, COUNT(*) AS n FROM tickets GROUP BY category ORDER BY n DESC")]
        avg_days = conn.execute(
            "SELECT ROUND(AVG(julianday(closed_at) - julianday(created_at)), 1) "
            "FROM tickets WHERE closed_at IS NOT NULL").fetchone()[0]
    return {"by_status": by_status, "by_category": by_category, "avg_days_to_close": avg_days}


class Credentials(BaseModel):
    email: str = Field(min_length=5, max_length=120)
    password: str = Field(min_length=8, max_length=200)


@app.post("/api/register", status_code=201)
def register(c: Credentials):
    try:
        with get_conn() as conn:
            cur = conn.execute(
                "INSERT INTO users (email, password_hash) VALUES (?, ?)",
                (c.email.lower(), hash_password(c.password)))
    except sqlite3.IntegrityError:
        raise HTTPException(409, "That email is already registered")
    return {"token": new_session(cur.lastrowid)}


@app.post("/api/login")
def login(c: Credentials):
    with get_conn() as conn:
        row = conn.execute(
            "SELECT id, password_hash FROM users WHERE email =?", (c.email.lower(),)).fetchone()
    if row is None or not verify_password(c.password, row["password_hash"]):
        raise HTTPException(401, "Wrong email or password")
    return {"token": new_session(row["id"])}


STATIC = Path(__file__).resolve().parent.parent / "static"
app.mount("/", StaticFiles(directory=STATIC, html=True), name="static")