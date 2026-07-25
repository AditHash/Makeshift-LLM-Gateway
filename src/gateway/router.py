from gateway.adapters.base import BaseAdapter
from gateway.adapters.gemini_adapter import GeminiAdapter
from gateway.adapters.groq_adapter import GroqAdapter
from gateway.adapters.mistral_adapter import MistralAdapter
from gateway.schemas import UnifiedRequest, UnifiedResponse

# Plain lookup table for now. Smart/policy-based routing (auto-selecting a
# provider based on prompt content, cost, load, etc. instead of the caller
# naming it) is a later step, on top of this.
ADAPTERS: dict[str, BaseAdapter] = {
    "groq": GroqAdapter(),
    "gemini": GeminiAdapter(),
    "mistral": MistralAdapter(),
}


def get_adapter(provider: str) -> BaseAdapter:
    try:
        return ADAPTERS[provider]
    except KeyError:
        raise ValueError(f"Unknown provider: {provider!r}. Known providers: {list(ADAPTERS)}")


def resolve(request: UnifiedRequest) -> tuple[BaseAdapter, UnifiedRequest]:
    """Shared by route() and streaming: parse "<provider>/<model>" (e.g.
    "groq/openai/gpt-oss-120b" or "gemini/gemini-3.5-flash") and return the
    matching adapter plus a copy of the request with the provider prefix
    stripped back off the model field.

    str.partition splits on the *first* "/" only, which matters here since
    Groq's own model names already contain a slash (openai/gpt-oss-120b).
    """
    provider, separator, model = request.model.partition("/")
    if not separator:
        raise ValueError(
            f"model must be in '<provider>/<model>' form, got {request.model!r}"
        )
    adapter = get_adapter(provider)
    provider_request = request.model_copy(update={"model": model})
    return adapter, provider_request


def route(request: UnifiedRequest) -> UnifiedResponse:
    """LiteLLM/OpenRouter-style entrypoint: model is "<provider>/<model>",
    the provider is a prefix on the model string, not a separate argument.
    """
    adapter, provider_request = resolve(request)
    return adapter.call(provider_request)
