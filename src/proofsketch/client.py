"""OpenAI-compatible client wrapper."""

from __future__ import annotations

import os
from dataclasses import dataclass
from typing import Any

from openai import OpenAI


@dataclass
class ClientConfig:
    api_key: str
    base_url: str
    model: str
    temperature: float = 0.0
    seed: int = 42


class ProofsketchClient:
    def __init__(self, config: ClientConfig | None = None):
        self.config = config or self._from_env()
        self._client = OpenAI(api_key=self.config.api_key, base_url=self.config.base_url)

    @classmethod
    def _from_env(cls) -> ClientConfig:
        return ClientConfig(
            api_key=os.environ.get("PROOFSKETCH_API_KEY", "missing"),
            base_url=os.environ.get("PROOFSKETCH_BASE_URL", "https://api.mimo.example/v1"),
            model=os.environ.get("PROOFSKETCH_MODEL", "mimo-7b-rl"),
            temperature=float(os.environ.get("PROOFSKETCH_TEMPERATURE", "0.0")),
            seed=int(os.environ.get("PROOFSKETCH_SEED", "42")),
        )

    def chat(self, messages: list[dict[str, str]], **overrides: Any) -> str:
        params: dict[str, Any] = {
            "model": self.config.model,
            "messages": messages,
            "temperature": self.config.temperature,
            "seed": self.config.seed,
        }
        params.update(overrides)
        resp = self._client.chat.completions.create(**params)
        return (resp.choices[0].message.content or "").strip()
