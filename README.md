# Makeshift LLM Gateway

A small AI Gateway built for learning — a single unified interface in front
of multiple LLM providers, in the spirit of LiteLLM/OpenRouter/Portkey.

## Why

Providers all have different request/response shapes, auth styles, and
param names. A gateway sits in front of them and normalizes that away,
plus adds the cross-cutting stuff providers don't give you: auth, rate
limiting, caching, retries, fallback, cost tracking, logging.

This project builds that up piece by piece to actually understand the
pattern, not just call an LLM API.

## Providers

Picked specifically for structurally different request/response schemas,
so the adapter layer has to do real translation work, not just pass
through:

| Provider | Schema shape |
|---|---|
| Groq | OpenAI-compatible (`messages`, `choices[0].message.content`) |
| Mistral | OpenAI-shaped `chat.complete()` |
| Gemini | `contents: [{role, parts: [{text}]}]`, role `model` not `assistant`, separate `system_instruction` |

## Architecture

```
UnifiedRequest  --[adapter.to_provider]-->  provider SDK call
                                                   |
UnifiedResponse <--[adapter.from_provider]-- raw provider response
```

- `src/gateway/schemas.py` — `UnifiedRequest` / `UnifiedResponse`, the
  gateway's internal shape every adapter translates to/from.
- `src/gateway/adapters/` — one adapter per provider, same interface
  (`BaseAdapter`: `to_provider`, `from_provider`, `call`).
- `src/gateway/router.py` — `route(request)` is the actual entrypoint.
  `model` is `"<provider>/<model>"` (LiteLLM/OpenRouter-style, e.g.
  `"groq/openai/gpt-oss-120b"`) — the provider is a prefix on the model
  string, not a separate argument.
- `src/experiments/` — the original raw per-provider quickstart scripts,
  kept as ground truth for what each provider's real API looks like.

## Setup

```bash
uv sync
cp .env.example .env
# fill in GROQ_API_KEY / MISTRAL_API_KEY / GEMINI_API_KEY, and set JWT_SECRET:
python -c "import secrets; print(secrets.token_urlsafe(32))"
```

## Usage

Direct Python call:

```python
from gateway.router import route
from gateway.schemas import UnifiedRequest

resp = route(UnifiedRequest(
    model="groq/openai/gpt-oss-120b",
    messages=[{"role": "user", "content": "hi"}],
))
print(resp.content)
```

Over HTTP:

```bash
uv run uvicorn gateway.main:app --reload
```

Sign up, log in, self-serve a virtual key, then call the gateway with it:

```bash
curl -X POST http://127.0.0.1:8000/v1/signup -H "Content-Type: application/json" \
  -d '{"username": "alice", "password": "hunter2"}'

TOKEN=$(curl -s -X POST http://127.0.0.1:8000/v1/login -H "Content-Type: application/json" \
  -d '{"username": "alice", "password": "hunter2"}' | python -c "import sys,json; print(json.load(sys.stdin)['access_token'])")

APIKEY=$(curl -s -X POST http://127.0.0.1:8000/v1/keys -H "Authorization: Bearer $TOKEN" \
  | python -c "import sys,json; print(json.load(sys.stdin)['api_key'])")

curl -X POST http://127.0.0.1:8000/v1/chat \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $APIKEY" \
  -d '{"model": "groq/openai/gpt-oss-120b", "messages": [{"role": "user", "content": "hi"}]}'
```

Two separate Bearer token types, don't mix them up: `/v1/login` returns a
**JWT** (1 hour TTL) that only unlocks `/v1/keys`; `/v1/keys` returns a
**virtual key** (`sk-...`, no expiry) that only unlocks `/v1/chat`.

Add `"stream": true` to the body and `curl -N` to see it stream (Groq only
for now — Mistral/Gemini streaming isn't implemented yet).

Swap the `model` prefix (`groq/`, `mistral/`, `gemini/`) to switch
providers — same call shape either way.

## API reference

Interactive docs (Swagger UI) at `/docs`, raw OpenAPI schema at
`/openapi.json`, once the server is running.

| Endpoint | Auth | Body | Returns |
|---|---|---|---|
| `POST /v1/signup` | none | `{username, password}` | `{username}` — 201, or 409 if taken |
| `POST /v1/login` | none | `{username, password}` | `{access_token, token_type}` — a JWT, 1 hour TTL |
| `POST /v1/keys` | `Authorization: Bearer <jwt>` | — | `{api_key}` — a virtual key (`sk-...`), shown once |
| `POST /v1/chat` | `Authorization: Bearer <sk-...>` | `UnifiedRequest` (see `schemas.py`) | `UnifiedResponse`, or an SSE stream if `"stream": true` |

`/v1/chat` and `/v1/keys` deliberately take different token types — a JWT
proves "this is a logged-in user," a virtual key proves "this is an
authorized caller of the LLM gateway." Don't use one where the other's expected.

## Known limitations

- Virtual API keys (`src/gateway/keys.py`) are stored in SQLite
  (`gateway.db`, gitignored) as a hash — the raw key is shown once at
  creation and never persisted, only its SHA-256 hash. There's no
  expiry/revocation on virtual keys (JWTs from `/v1/login` do expire,
  after 1 hour).
- Streaming only works for Groq — `MistralAdapter.stream()` /
  `GeminiAdapter.stream()` raise `NotImplementedError` for now.
- All adapters are synchronous (blocking SDK calls); FastAPI dispatches
  them to a threadpool, which is correct today, but an async rewrite of
  the adapters is still a real future step, not done yet.

## Testing

No test framework wired up yet — smoke-test by running the snippets above
(or `tests/test_adapters.py` once it's filled in) against real API keys.

## Status

**Done**
- [x] Unified request/response schema
- [x] Groq adapter
- [x] Mistral adapter
- [x] Gemini adapter (multi-turn + system message translation)
- [x] Router with provider/model prefix dispatch
- [x] FastAPI server (`POST /v1/chat`)
- [x] SSE streaming (Groq only)
- [x] Virtual API keys (SQLite, hashed at rest)
- [x] Bearer token auth on `/v1/chat`
- [x] User management — signup/login (bcrypt passwords, `POST /v1/signup` `/v1/login`), self-serve key creation (`POST /v1/keys`, JWT-protected)

**Not started**
- [ ] Streaming for Mistral and Gemini
- [ ] Rate limiting (Redis token bucket per key)
- [ ] Retry / fallback across providers
- [ ] Usage logging + cost tracking (persisted, not just printed)
- [ ] Guardrails (PII / prompt injection / content filtering)
- [ ] Smart/policy-based routing (auto-selecting a provider, not caller-specified)
- [ ] Semantic caching
- [ ] Load balancing across multiple keys per provider
- [ ] Async adapters (currently synchronous, threadpool-dispatched)
- [ ] Virtual key expiry / revocation

## Changelog

### 2026-07-25
- Scaffolded `src/gateway` package (schemas, adapters, router, config) and
  moved the raw provider quickstart scripts into `src/experiments/`.
- Defined `UnifiedRequest` / `UnifiedResponse`.
- Implemented and live-tested Groq, Mistral, and Gemini adapters.
- Added `route()` — provider/model-prefix dispatch, LiteLLM-style.
- Added a FastAPI server (`POST /v1/chat`), synchronous for now since the
  adapters are still blocking SDK calls.
- Added SSE streaming for Groq (`stream()` on `BaseAdapter`); Mistral and
  Gemini stream() placeholders raise `NotImplementedError` until their
  SDK streaming shapes are verified live.
- Added in-memory virtual API keys (`src/gateway/keys.py`) and Bearer
  token auth (`src/gateway/auth.py`) on `/v1/chat`.
- Moved virtual key storage from in-memory to SQLite (`gateway.db`),
  storing only a SHA-256 hash of each key — needed once real users hold
  these keys, since a key must survive restarts and be visible across
  processes, and a leaked DB shouldn't hand out usable credentials.
- Added real user management: a `users` table (bcrypt-hashed passwords),
  `virtual_keys.user_id` as a foreign key instead of a free-text label,
  `POST /v1/signup` / `/v1/login` (JWT, 1 hour TTL), and `POST /v1/keys`
  so a logged-in user can self-serve their own virtual key instead of
  keys being generated by hand from a script.
- Added OpenAPI metadata (title/description, per-endpoint summaries/tags)
  so `/docs` is actually useful, plus a written API reference in this
  README for anyone not opening Swagger UI.
