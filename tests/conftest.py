"""FakeClient pattern for offline tests."""

from __future__ import annotations

import json
from collections.abc import Callable

import pytest

from proofsketch.client import ClientConfig, ProofsketchClient


class FakeClient(ProofsketchClient):
    def __init__(self, responder: Callable[[list[dict[str, str]]], str]):
        self.config = ClientConfig(
            api_key="test", base_url="http://test", model="fake",
            temperature=0.0, seed=42,
        )
        self._responder = responder

    def chat(self, messages, **overrides):  # type: ignore[override]
        return self._responder(messages)


@pytest.fixture
def make_client():
    def _factory(payload):
        text = payload if isinstance(payload, str) else json.dumps(payload)
        return FakeClient(responder=lambda _msgs: text)
    return _factory
