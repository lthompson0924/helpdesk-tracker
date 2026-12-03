import os
import sqlite3
from pathlib import Path

DB_PATH = os.environ.get("DB_PATH", "helpdesk.db")
SCHEMA = Path(__file__).with_names("schema.sql")


def get_conn():
  conn = sqlite3.connect(DB_PATH)
  conn.row_factory = sqlite3.Row  # rows behave like dicts
  conn.execute("PRAGMA foreign_keys = ON")
  return conn

def init_db():
  with get_conn() as conn:
    conn.executescript(SCHEMA.read_text())
