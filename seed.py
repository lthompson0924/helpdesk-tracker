import random
from app.db import get_conn, init_db

CATEGORIES = ["printer", "email", "login", "wifi", "software", "hardware"]
TITLES = ["Cannot print", "Password reset", "Wi-Fi keeps dropping", "Email not syncing", "Software install request", "Screen flickers"]

init_db()
with get_conn() as conn:
    for i in range(50):
        status = random.choice(["open", "in_progress", "closed"])
        conn.execute(
            "INSERT INTO tickets (title, category, priority, status, created_at, closed_at) "
            "VALUES (?, ?, ?, ?, datetime('now', ?), "
            "CASE WHEN ? = 'closed' THEN datetime('now', ?) END)",
            (random.choice(TITLES), random.choice(CATEGORIES), random.choice(["low", "medium", "high"]), status,
            f"-{random.randint(5, 60)} days", status, f"-{random.randint(0, 4)} days"),
        )
print("seeded")