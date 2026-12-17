"""Текстова модель для асистента бази знань і опису знімків екрана.

Сервіс залежить лише від протоколу TextLlm; у тестах і демонстраційному
режимі підставляється підмінна модель без звернень до API.
"""

from __future__ import annotations

import time
from dataclasses import dataclass
from typing import Protocol


@dataclass
class LlmReply:
    text: str
    tokens: int = 0


class TextLlm(Protocol):
    model_name: str

    def generate(self, system: str, prompt: str) -> LlmReply: ...

    def describe_image(self, system: str, image: bytes, mime_type: str) -> LlmReply: ...


class GeminiTextLlm:
    """Gemini через google-genai з повторними спробами на 429/503."""

    def __init__(self, model_name: str, api_key: str | None = None, client=None):
        self.model_name = model_name
        self._api_key = api_key
        self._client = client

    @property
    def client(self):
        if self._client is None:
            from google import genai

            self._client = genai.Client(api_key=self._api_key) if self._api_key else genai.Client()
        return self._client

    def _call(self, system: str, contents) -> LlmReply:
        from google.genai import types

        config = types.GenerateContentConfig(system_instruction=system, temperature=0.2)
        for attempt in range(5):
            try:
                resp = self.client.models.generate_content(
                    model=self.model_name, contents=contents, config=config
                )
                break
            except Exception as exc:  # noqa: BLE001
                msg = str(exc)
                if attempt == 4 or not ("429" in msg or "503" in msg or "500" in msg):
                    raise
                time.sleep(5 * (attempt + 1))
        usage = getattr(resp, "usage_metadata", None)
        tokens = int(getattr(usage, "total_token_count", 0) or 0) if usage else 0
        return LlmReply(text=resp.text or "", tokens=tokens)

    def generate(self, system: str, prompt: str) -> LlmReply:
        return self._call(system, prompt)

    def describe_image(self, system: str, image: bytes, mime_type: str) -> LlmReply:
        from google.genai import types

        part = types.Part.from_bytes(data=image, mime_type=mime_type)
        return self._call(system, [part, "Опиши цей екран для аудиту доступності."])
