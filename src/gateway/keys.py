import secrets
from datetime import datetime, timezone

# In-memory only, deliberately: there's one shared set of provider keys
# today (not per-user), so a virtual key just needs to prove "a known
# caller is calling" — nothing downstream needs it to survive a restart
# yet. Upgrade to real persistence once usage tracking needs it.
_KEYS: dict[str, dict] = {}


def generate_key(name: str) -> str:
    key = f"sk-{secrets.token_urlsafe(32)}"
    _KEYS[key] = {"name": name, "created_at": datetime.now(timezone.utc).isoformat()}
    return key


def lookup_key(key: str) -> dict | None:
    return _KEYS.get(key)
