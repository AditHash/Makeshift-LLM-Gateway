from gateway.adapters.base import BaseAdapter
from gateway.schemas import UnifiedRequest, UnifiedResponse

# Reference: src/experiments/mistral_test.py — client.chat.complete(),
# also OpenAI-shaped for the plain stateless call.


class MistralAdapter(BaseAdapter):
    def to_provider(self, request: UnifiedRequest) -> dict:
        raise NotImplementedError

    def from_provider(self, raw_response) -> UnifiedResponse:
        raise NotImplementedError

    def call(self, request: UnifiedRequest) -> UnifiedResponse:
        raise NotImplementedError
