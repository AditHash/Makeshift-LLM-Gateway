from collections.abc import Iterator

from google import genai

from gateway import config
from gateway.adapters.base import BaseAdapter
from gateway.schemas import StreamChunk, UnifiedRequest, UnifiedResponse

# Reference: src/experiments/gemini_test.py used client.interactions.create()
# with a single `input` string, which can't carry multi-turn/role structure.
# This adapter uses client.models.generate_content() instead, which takes
# `contents: [{role, parts: [{text}]}]` — the real translation work:
#   - Gemini uses "model" for the assistant role, not "assistant".
#   - Gemini has no "system" role inside contents; a system message is
#     pulled out and passed separately as system_instruction.
#   - max_tokens -> max_output_tokens; reasoning -> thinking_config.thinking_level.


class GeminiAdapter(BaseAdapter):
    def __init__(self):
        self.client = genai.Client(api_key=config.GEMINI_API_KEY)

    def to_provider(self, request: UnifiedRequest) -> dict:
        contents = []
        system_instruction = None

        for message in request.messages:
            role = message["role"]
            if role == "system":
                system_instruction = message["content"]
                continue
            gemini_role = "model" if role == "assistant" else "user"
            contents.append({"role": gemini_role, "parts": [{"text": message["content"]}]})

        generation_config = {
            "temperature": request.temperature,
            "top_p": request.top_p,
            "max_output_tokens": request.max_tokens,
        }
        if system_instruction is not None:
            generation_config["system_instruction"] = system_instruction
        if request.reasoning is not None:
            generation_config["thinking_config"] = {"thinking_level": request.reasoning}

        return {
            "model": request.model,
            "contents": contents,
            "config": generation_config,
        }

    def from_provider(self, raw_response) -> UnifiedResponse:
        return UnifiedResponse(
            content=raw_response.text,
            model=raw_response.model_version,
        )

    def call(self, request: UnifiedRequest) -> UnifiedResponse:
        payload = self.to_provider(request)
        raw_response = self.client.models.generate_content(**payload)
        return self.from_provider(raw_response)

    def stream(self, request: UnifiedRequest) -> Iterator[StreamChunk]:
        # TODO: client.models.generate_content_stream(**payload) exists on
        # the installed SDK, but whether each chunk's .text is the
        # incremental delta or the cumulative text hasn't been verified
        # live yet. Groq streaming ships first.
        raise NotImplementedError("Gemini streaming not implemented yet")
