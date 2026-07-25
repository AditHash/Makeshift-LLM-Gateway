from pydantic import BaseModel


class UnifiedRequest(BaseModel):
    """The gateway's internal request shape — every adapter translates this
    into its provider's own request format in `to_provider()`.

    Field-to-provider mapping (see src/experiments/ for the raw calls):
      - model, messages: passed through by name on all three providers,
        except Gemini, whose GeminiAdapter must convert `messages`
        (role: "user"/"assistant") into `contents` (role: "user"/"model").
      - temperature, max_tokens, top_p: universal generation params, just
        renamed per provider (e.g. max_tokens -> max_completion_tokens on
        Groq, -> max_output_tokens on Gemini).
      - reasoning: maps to Groq's `reasoning_effort` and Gemini's
        `thinking_level` (different allowed values per provider — that
        validation belongs in each adapter, not here). Mistral has no
        equivalent, so this stays optional.
    """

    model: str
    messages: list[dict[str, str]]
    temperature: float = 0.5
    max_tokens: int = 1024
    top_p: float = 1.0
    reasoning: str | None = None
    stream: bool = False


class StreamChunk(BaseModel):
    """One incremental piece of a streamed response — what `adapter.stream()`
    yields, translated the same way `from_provider()` translates a full
    response. `main.py` frames each chunk as one SSE `data: ...` event.
    """

    content: str


class UnifiedResponse(BaseModel):
    """What every adapter normalizes a provider's raw response into, via
    `from_provider()`.

    Field-to-provider mapping:
      - content: the generated text. Groq -> chunk.choices[0].delta.content
        (streamed) or .message.content (non-stream); Mistral ->
        response.choices[0].message.content; Gemini -> interaction.output_text.
      - model: which model actually produced the response — useful once
        the gateway is routing across providers and you need to know what
        was called, not just what was requested.
    """

    content: str
    model: str
