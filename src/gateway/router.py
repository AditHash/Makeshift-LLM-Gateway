"""Maps a provider name to its adapter instance.

TODO: once the three adapters actually work (tested standalone), wire
them up here, e.g.:

    from gateway.adapters.groq_adapter import GroqAdapter
    from gateway.adapters.gemini_adapter import GeminiAdapter
    from gateway.adapters.mistral_adapter import MistralAdapter

    ADAPTERS = {
        "groq": GroqAdapter(),
        "gemini": GeminiAdapter(),
        "mistral": MistralAdapter(),
    }

Smart/policy-based routing (choosing a provider automatically rather than
taking it as an explicit request field) comes later — this file starts as
a plain lookup table.
"""
