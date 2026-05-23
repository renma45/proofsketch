"""ProofOutline schema — structured proof tree for informal-to-formal sketching."""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field


class ProofStep(BaseModel):
    """A single step in a proof outline."""

    kind: Literal[
        "given",
        "definition",
        "lemma",
        "case",
        "induction_base",
        "induction_step",
        "contradiction",
        "conclusion",
    ] = Field(description="The role of this step in the argument")
    statement: str = Field(description="The proposition being asserted at this step")
    justification: str = Field(
        default="",
        description="Why this step follows (theorem name, prior step ref, axiom, etc.)",
    )
    depends_on: list[int] = Field(
        default_factory=list,
        description="Indices of prior steps this one builds on",
    )


class ProofOutline(BaseModel):
    """A structured proof tree — the deterministic contract between LLM and renderer."""

    claim: str = Field(description="The proposition being proved, stated precisely")
    strategy: Literal[
        "direct",
        "contradiction",
        "induction",
        "case_analysis",
        "construction",
        "contrapositive",
    ] = Field(description="The overall proof strategy")
    assumptions: list[str] = Field(
        default_factory=list,
        description="Hypotheses or axioms relied on",
    )
    steps: list[ProofStep] = Field(min_length=1, description="Ordered proof steps")
    conclusion: str = Field(description="Final restatement of the claim, now proved")
    confidence: float = Field(default=1.0, ge=0.0, le=1.0)
    open_subgoals: list[str] = Field(
        default_factory=list,
        description="Steps the model could not justify rigorously and flagged as gaps",
    )

    def to_markdown(self) -> str:
        """Render the outline as Markdown suitable for a paper or notebook."""
        lines = [f"# Proof: {self.claim}", ""]
        lines.append(f"**Strategy:** {self.strategy.replace('_', ' ').title()}")
        lines.append(f"**Confidence:** {self.confidence:.2f}")
        lines.append("")
        if self.assumptions:
            lines.append("## Assumptions")
            for a in self.assumptions:
                lines.append(f"- {a}")
            lines.append("")
        lines.append("## Steps")
        for i, step in enumerate(self.steps, start=1):
            label = step.kind.replace("_", " ").title()
            lines.append(f"{i}. **[{label}]** {step.statement}")
            if step.justification:
                lines.append(f"   _Justification:_ {step.justification}")
            if step.depends_on:
                refs = ", ".join(str(d) for d in step.depends_on)
                lines.append(f"   _Depends on:_ steps {refs}")
        lines.append("")
        lines.append("## Conclusion")
        lines.append(self.conclusion)
        if self.open_subgoals:
            lines.append("")
            lines.append("## Open subgoals")
            for g in self.open_subgoals:
                lines.append(f"- ⚠️ {g}")
        return "\n".join(lines)

    def has_gaps(self) -> bool:
        """True if any step lacks a justification or open subgoals are flagged."""
        if self.open_subgoals:
            return True
        return any(not s.justification and s.kind != "given" for s in self.steps)
