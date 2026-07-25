from datetime import datetime, timedelta, timezone

import jwt

from gateway.config import JWT_SECRET

ALGORITHM = "HS256"
TOKEN_TTL = timedelta(hours=1)


def create_access_token(user: dict) -> str:
    payload = {
        "sub": str(user["id"]),
        "username": user["username"],
        "exp": datetime.now(timezone.utc) + TOKEN_TTL,
    }
    return jwt.encode(payload, JWT_SECRET, algorithm=ALGORITHM)


def decode_access_token(token: str) -> dict | None:
    try:
        payload = jwt.decode(token, JWT_SECRET, algorithms=[ALGORITHM])
    except jwt.InvalidTokenError:
        return None
    return {"id": int(payload["sub"]), "username": payload["username"]}
