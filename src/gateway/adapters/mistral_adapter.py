from collections.abc import Iterator

from mistralai.client import Mistral

from gateway import config
from gateway.adapters.base import BaseAdapter
from gateway.schemas import StreamChunk, UnifiedRequest, UnifiedResponse

# Reference: src/experiments/mistral_test.py — client.chat.complete(), also
# OpenAI-shaped for the plain stateless call. Mistral has no equivalent of
# Groq's reasoning_effort / Gemini's thinking_level, so `reasoning` is
# simply dropped here rather than passed through.


class MistralAdapter(BaseAdapter):
    def __init__(self):
        self.client = Mistral(api_key=config.MISTRAL_API_KEY)

    def to_provider(self, request: UnifiedRequest) -> dict:
        return {
            "model": request.model,
            "messages": request.messages,
            "temperature": request.temperature,
            "max_tokens": request.max_tokens,
            "top_p": request.top_p,
        }

    def from_provider(self, raw_response) -> UnifiedResponse:
        return UnifiedResponse(
            content=raw_response.choices[0].message.content,
            model=raw_response.model,
        )

    def call(self, request: UnifiedRequest) -> UnifiedResponse:
        payload = self.to_provider(request)
        raw_response = self.client.chat.complete(**payload)
        return self.from_provider(raw_response)

    def stream(self, request: UnifiedRequest) -> Iterator[StreamChunk]:
        # TODO: client.chat.stream(**payload) exists on the installed SDK,
        # but the exact event shape (event.data.choices[0].delta.content?)
        # hasn't been verified live yet. Groq streaming ships first.
        raise NotImplementedError("Mistral streaming not implemented yet")
