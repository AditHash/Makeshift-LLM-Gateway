import hashlib
import secrets
from datetime import datetime, timezone

from gateway.db import get_conn

# Only a hash of the key is ever stored — like a password, the raw key
# should not be recoverable from the database.


def _hash(key: str) -> str:
    # SHA-256, not bcrypt/scrypt: those are for low-entropy human
    # passwords that need deliberate slowness against brute force. This
    # key is already 256 bits of secrets.token_urlsafe randomness, so a
    # fast cryptographic hash is the right tool, not the wrong shortcut.
    return hashlib.sha256(key.encode()).hexdigest()


def generate_key(user_id: int) -> str:
    key = f"sk-{secrets.token_urlsafe(32)}"
    with get_conn() as conn:
        conn.execute(
            "INSERT INTO virtual_keys (key_hash, user_id, created_at) VALUES (?, ?, ?)",
            (_hash(key), user_id, datetime.now(timezone.utc).isoformat()),
        )
    return key  # shown once — only the hash is ever persisted


def lookup_key(key: str) -> dict | None:
    with get_conn() as conn:
        row = conn.execute(
            """
            SELECT virtual_keys.user_id, users.username, virtual_keys.created_at
            FROM virtual_keys JOIN users ON users.id = virtual_keys.user_id
            WHERE virtual_keys.key_hash = ?
            """,
            (_hash(key),),
        ).fetchone()
    if row is None:
        return None
    user_id, username, created_at = row
    return {"user_id": user_id, "username": username, "created_at": created_at}
