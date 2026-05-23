"""sketch() — main orchestrator: claim → ProofOutline."""

from __future__ import annotations

import json

from proofsketch.client import ProofsketchClient
from proofsketch.prompts import build_messages
from proofsketch.proof import ProofOutline


def sketch(claim: str, client: ProofsketchClient | None = None) -> ProofOutline:
    """Translate an informal claim into a structured proof outline.

    Raises:
        ValueError: if the model output is unparseable or fails validation.
    """
    client = client or ProofsketchClient()
    messages = build_messages(claim)
    raw = _strip_fences(client.chat(messages))
    try:
        payload = json.loads(raw)
    except json.JSONDecodeError as exc:
        raise ValueError(f"model returned non-JSON output: {raw[:200]}") from exc
    return ProofOutline.model_validate(payload)


def _strip_fences(text: str) -> str:
    text = text.strip()
    if text.startswith("```"):
        lines = text.split("\n")
        if lines[0].startswith("```"):
            lines = lines[1:]
        if lines and lines[-1].strip() == "```":
            lines = lines[:-1]
        text = "\n".join(lines).strip()
    return text
