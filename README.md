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
cp .env.example .env   # fill in GROQ_API_KEY / MISTRAL_API_KEY / GEMINI_API_KEY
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

```python
from gateway.keys import generate_key
print(generate_key("my-app"))   # sk-... — persisted to gateway.db (SQLite),
                                 # so this works even from a separate script
                                 # while the server is running elsewhere
```

```bash
curl -X POST http://127.0.0.1:8000/v1/chat \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer sk-..." \
  -d '{"model": "groq/openai/gpt-oss-120b", "messages": [{"role": "user", "content": "hi"}]}'
```

Add `"stream": true` to the body and `curl -N` to see it stream (Groq only
for now — Mistral/Gemini streaming isn't implemented yet).

Swap the `model` prefix (`groq/`, `mistral/`, `gemini/`) to switch
providers — same call shape either way.

## Known limitations

- Virtual API keys (`src/gateway/keys.py`) are stored in SQLite
  (`gateway.db`, gitignored) as a hash — the raw key is shown once at
  creation and never persisted, only its SHA-256 hash. There's no
  expiry/revocation and no separate concept of a "user" yet (a key just
  carries a free-text `name`).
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

**Not started**
- [ ] User management (keys currently carry a free-text `name`, no real user/account entity or key-to-user ownership model)
- [ ] Streaming for Mistral and Gemini
- [ ] Rate limiting (Redis token bucket per key)
- [ ] Retry / fallback across providers
- [ ] Usage logging + cost tracking (persisted, not just printed)
- [ ] Guardrails (PII / prompt injection / content filtering)
- [ ] Smart/policy-based routing (auto-selecting a provider, not caller-specified)
- [ ] Semantic caching
- [ ] Load balancing across multiple keys per provider
- [ ] Async adapters (currently synchronous, threadpool-dispatched)
- [ ] Key expiry / revocation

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
