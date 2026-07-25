from gateway.adapters.base import BaseAdapter
from gateway.schemas import UnifiedRequest, UnifiedResponse

# Reference: src/experiments/gemini_test.py — currently uses
# client.interactions.create(input=<single string>), which can't carry
# multi-turn role structure. Open decision (see chat notes): switch to
# client.models.generate_content() with contents: [{role, parts: [{text}]}]
# so multi-turn + system messages survive translation. Note Gemini uses
# "model" instead of "assistant" for the assistant role.


class GeminiAdapter(BaseAdapter):
    def to_provider(self, request: UnifiedRequest) -> dict:
        raise NotImplementedError

    def from_provider(self, raw_response) -> UnifiedResponse:
        raise NotImplementedError

    def call(self, request: UnifiedRequest) -> UnifiedResponse:
        raise NotImplementedError
