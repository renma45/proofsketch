"""Tests for ProofOutline schema and rendering."""

from __future__ import annotations

import pytest
from pydantic import ValidationError

from proofsketch.proof import ProofOutline, ProofStep


def _basic_outline() -> ProofOutline:
    return ProofOutline(
        claim="sum of two even integers is even",
        strategy="direct",
        assumptions=["definition of even"],
        steps=[
            ProofStep(kind="given", statement="let a, b be even"),
            ProofStep(kind="definition", statement="a=2j, b=2k",
                      justification="def of even", depends_on=[1]),
            ProofStep(kind="conclusion", statement="a+b=2(j+k) is even",
                      justification="closure of integers under +", depends_on=[2]),
        ],
        conclusion="QED",
        confidence=0.95,
    )


def test_basic_outline_renders_markdown():
    md = _basic_outline().to_markdown()
    assert "# Proof:" in md
    assert "Strategy" in md
    assert "Conclusion" in md


def test_outline_with_no_steps_rejected():
    with pytest.raises(ValidationError):
        ProofOutline(claim="x", strategy="direct", steps=[], conclusion="y")


def test_open_subgoals_flag_gaps():
    outline = _basic_outline()
    outline.open_subgoals = ["closure not justified rigorously"]
    assert outline.has_gaps()


def test_no_gaps_when_clean():
    assert not _basic_outline().has_gaps()


def test_unjustified_lemma_flagged():
    outline = ProofOutline(
        claim="x",
        strategy="direct",
        steps=[
            ProofStep(kind="given", statement="hypothesis"),
            ProofStep(kind="lemma", statement="bare assertion"),  # no justification
        ],
        conclusion="qed",
    )
    assert outline.has_gaps()


def test_invalid_strategy_rejected():
    with pytest.raises(ValidationError):
        ProofOutline(claim="x", strategy="vibes", steps=[
            ProofStep(kind="given", statement="x"),
        ], conclusion="y")
