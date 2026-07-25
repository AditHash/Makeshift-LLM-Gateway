"""FastAPI entrypoint — not wired up yet.

Build order: get the three adapters working standalone first (call them
from a plain script/REPL, no server involved), then come back and add a
POST /v1/chat endpoint here that uses gateway.router.ADAPTERS.

fastapi/uvicorn aren't in pyproject.toml yet on purpose — add them
(`uv add fastapi uvicorn`) once you actually reach this step.
"""
