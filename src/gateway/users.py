from datetime import datetime, timezone

import bcrypt

from gateway.db import get_conn


def create_user(username: str, password: str) -> int:
    password_hash = bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()
    with get_conn() as conn:
        cursor = conn.execute(
            "INSERT INTO users (username, password_hash, created_at) VALUES (?, ?, ?)",
            (username, password_hash, datetime.now(timezone.utc).isoformat()),
        )
        return cursor.lastrowid


def verify_user(username: str, password: str) -> dict | None:
    with get_conn() as conn:
        row = conn.execute(
            "SELECT id, password_hash FROM users WHERE username = ?", (username,)
        ).fetchone()
    if row is None:
        return None
    user_id, password_hash = row
    if not bcrypt.checkpw(password.encode(), password_hash.encode()):
        return None
    return {"id": user_id, "username": username}
