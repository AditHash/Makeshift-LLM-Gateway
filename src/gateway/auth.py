from fastapi import Header, HTTPException

from gateway.keys import lookup_key
from gateway.session import decode_access_token


def require_api_key(authorization: str | None = Header(default=None)) -> dict:
    """Guards /v1/chat — a virtual key (sk-...), not a user session."""
    if authorization is None or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Missing or malformed Authorization header")
    record = lookup_key(authorization.removeprefix("Bearer "))
    if record is None:
        raise HTTPException(status_code=401, detail="Invalid API key")
    return record


def require_user(authorization: str | None = Header(default=None)) -> dict:
    """Guards self-serve user endpoints (e.g. creating a virtual key) — a
    JWT from /v1/login, not a virtual key."""
    if authorization is None or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Missing or malformed Authorization header")
    user = decode_access_token(authorization.removeprefix("Bearer "))
    if user is None:
        raise HTTPException(status_code=401, detail="Invalid or expired token")
    return user
