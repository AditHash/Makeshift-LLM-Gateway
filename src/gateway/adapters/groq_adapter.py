from gateway.adapters.base import BaseAdapter
from gateway.schemas import UnifiedRequest, UnifiedResponse

# Reference: src/experiments/groq_test.py — OpenAI-compatible shape,
# should be close to an identity mapping.


class GroqAdapter(BaseAdapter):
    def to_provider(self, request: UnifiedRequest) -> dict:
        raise NotImplementedError

    def from_provider(self, raw_response) -> UnifiedResponse:
        raise NotImplementedError

    def call(self, request: UnifiedRequest) -> UnifiedResponse:
        raise NotImplementedError
