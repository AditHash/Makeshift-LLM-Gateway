from collections.abc import Iterator

from groq import Groq

from gateway import config
from gateway.adapters.base import BaseAdapter
from gateway.schemas import StreamChunk, UnifiedRequest, UnifiedResponse

# Reference: src/experiments/groq_test.py — OpenAI-compatible shape,
# close to an identity mapping. The only real translation is the field
# rename (max_tokens -> max_completion_tokens) and making reasoning
# optional (Groq calls it reasoning_effort, and not every request sets it).


class GroqAdapter(BaseAdapter):
    def __init__(self):
        self.client = Groq(api_key=config.GROQ_API_KEY)

    def to_provider(self, request: UnifiedRequest) -> dict:
        payload = {
            "model": request.model,
            "messages": request.messages,
            "temperature": request.temperature,
            "max_completion_tokens": request.max_tokens,
            "top_p": request.top_p,
        }
        if request.reasoning is not None:
            payload["reasoning_effort"] = request.reasoning
        return payload

    def from_provider(self, raw_response) -> UnifiedResponse:
        return UnifiedResponse(
            content=raw_response.choices[0].message.content,
            model=raw_response.model,
        )

    def call(self, request: UnifiedRequest) -> UnifiedResponse:
        payload = self.to_provider(request)
        raw_response = self.client.chat.completions.create(**payload)
        return self.from_provider(raw_response)

    def stream(self, request: UnifiedRequest) -> Iterator[StreamChunk]:
        payload = self.to_provider(request)
        payload["stream"] = True
        for chunk in self.client.chat.completions.create(**payload):
            delta = chunk.choices[0].delta.content
            if delta:
                yield StreamChunk(content=delta)
