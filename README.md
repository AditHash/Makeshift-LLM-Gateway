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

```python
from gateway.router import route
from gateway.schemas import UnifiedRequest

resp = route(UnifiedRequest(
    model="groq/openai/gpt-oss-120b",
    messages=[{"role": "user", "content": "hi"}],
))
print(resp.content)
```

Swap the `model` prefix (`groq/`, `mistral/`, `gemini/`) to switch
providers — same call shape either way.

## Testing

No test framework wired up yet — smoke-test by running the snippet above
(or `tests/test_adapters.py` once it's filled in) against real API keys.

## Status

**Done**
- [x] Unified request/response schema
- [x] Groq adapter
- [x] Mistral adapter
- [x] Gemini adapter (multi-turn + system message translation)
- [x] Router with provider/model prefix dispatch

**Not started**
- [ ] FastAPI server (`POST /v1/chat`) — nothing works over HTTP yet
- [ ] Streaming responses (SSE)
- [ ] Virtual API keys / auth (gateway-issued keys mapped to real provider keys)
- [ ] Rate limiting (Redis token bucket per key)
- [ ] Retry / fallback across providers
- [ ] Usage logging + cost tracking (persisted, not just printed)
- [ ] Guardrails (PII / prompt injection / content filtering)
- [ ] Smart/policy-based routing (auto-selecting a provider, not caller-specified)
- [ ] Semantic caching
- [ ] Load balancing across multiple keys per provider

## Changelog

### 2026-07-25
- Scaffolded `src/gateway` package (schemas, adapters, router, config) and
  moved the raw provider quickstart scripts into `src/experiments/`.
- Defined `UnifiedRequest` / `UnifiedResponse`.
- Implemented and live-tested Groq, Mistral, and Gemini adapters.
- Added `route()` — provider/model-prefix dispatch, LiteLLM-style.
