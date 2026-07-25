from gateway.adapters.base import BaseAdapter
from gateway.adapters.gemini_adapter import GeminiAdapter
from gateway.adapters.groq_adapter import GroqAdapter
from gateway.adapters.mistral_adapter import MistralAdapter

# Plain lookup table for now — the caller picks the provider explicitly.
# Smart/policy-based routing (auto-selecting a provider from the request
# instead of taking it as a field) is a later step, on top of this.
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
