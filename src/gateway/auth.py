from fastapi import Header, HTTPException

from gateway.keys import lookup_key


def require_api_key(authorization: str | None = Header(default=None)) -> dict:
    if authorization is None or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Missing or malformed Authorization header")
    record = lookup_key(authorization.removeprefix("Bearer "))
    if record is None:
        raise HTTPException(status_code=401, detail="Invalid API key")
    return record
