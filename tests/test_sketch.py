"""End-to-end sketch() tests with FakeClient."""

from __future__ import annotations

import pytest

from proofsketch.core import sketch


def test_sketch_direct_proof(make_client):
    payload = {
        "claim": "sum of two even integers is even",
        "strategy": "direct",
        "assumptions": ["definition of even"],
        "steps": [
            {"kind": "given", "statement": "a, b even", "justification": "", "depends_on": []},
            {"kind": "definition", "statement": "a=2j, b=2k",
             "justification": "def of even", "depends_on": [1]},
            {"kind": "conclusion", "statement": "a+b is even",
             "justification": "2(j+k)", "depends_on": [2]},
        ],
        "conclusion": "QED",
        "confidence": 0.95,
        "open_subgoals": [],
    }
    outline = sketch("sum of two even integers is even", client=make_client(payload))
    assert outline.strategy == "direct"
    assert len(outline.steps) == 3
    assert not outline.has_gaps()


def test_sketch_strips_markdown_fences(make_client):
    payload = """```json
{"claim": "x", "strategy": "direct",
 "assumptions": [],
 "steps": [{"kind": "given", "statement": "x", "justification": "", "depends_on": []}],
 "conclusion": "y", "confidence": 1.0, "open_subgoals": []}
```"""
    outline = sketch("trivial", client=make_client(payload))
    assert outline.claim == "x"


def test_sketch_rejects_garbage(make_client):
    with pytest.raises(ValueError):
        sketch("nonsense", client=make_client("not json"))


def test_sketch_with_gaps(make_client):
    payload = {
        "claim": "Riemann hypothesis",
        "strategy": "direct",
        "assumptions": [],
        "steps": [
            {"kind": "given", "statement": "consider zeta", "justification": "", "depends_on": []},
        ],
        "conclusion": "tba",
        "confidence": 0.05,
        "open_subgoals": ["all of it"],
    }
    outline = sketch("RH", client=make_client(payload))
    assert outline.has_gaps()
    assert outline.confidence < 0.1


def test_sketch_induction(make_client):
    payload = {
        "claim": "1+2+...+n = n(n+1)/2",
        "strategy": "induction",
        "assumptions": ["n is a positive integer"],
        "steps": [
            {"kind": "induction_base", "statement": "n=1: 1 = 1*2/2",
             "justification": "arithmetic", "depends_on": []},
            {"kind": "induction_step", "statement": "assume true for n=k, show n=k+1",
             "justification": "induction hypothesis", "depends_on": [1]},
            {"kind": "conclusion", "statement": "by induction, holds for all n",
             "justification": "principle of mathematical induction", "depends_on": [2]},
        ],
        "conclusion": "QED",
        "confidence": 0.97,
        "open_subgoals": [],
    }
    outline = sketch("Gauss sum", client=make_client(payload))
    assert outline.strategy == "induction"
