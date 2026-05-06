import sqlite3
from datetime import datetime, timezone
from pathlib import Path

DB_PATH = Path(__file__).parent / "messages.db"


def get_conn():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    with get_conn() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                message_id TEXT UNIQUE NOT NULL,
                channel_name TEXT NOT NULL,
                author TEXT NOT NULL,
                content TEXT NOT NULL,
                timestamp TEXT NOT NULL,
                created_at TEXT NOT NULL DEFAULT (datetime('now'))
            )
        """)
        conn.commit()


def save_message(message_id: str, channel_name: str, author: str, content: str, timestamp: datetime):
    with get_conn() as conn:
        conn.execute(
            """
            INSERT OR IGNORE INTO messages (message_id, channel_name, author, content, timestamp)
            VALUES (?, ?, ?, ?, ?)
            """,
            (message_id, channel_name, author, content, timestamp.isoformat()),
        )
        conn.commit()


def get_messages_since(since: datetime) -> list[dict]:
    with get_conn() as conn:
        rows = conn.execute(
            "SELECT * FROM messages WHERE timestamp >= ? ORDER BY channel_name, timestamp",
            (since.isoformat(),),
        ).fetchall()
    return [dict(row) for row in rows]
