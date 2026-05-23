# proofsketch

[![CI](https://github.com/renma45/proofsketch/actions/workflows/ci.yml/badge.svg)](https://github.com/renma45/proofsketch/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/downloads/)

Sketch structured proof outlines for informal mathematical claims, powered by [Xiaomi MiMo](https://huggingface.co/XiaomiMiMo) reasoning models.

`proofsketch` reads a claim like *"the sum of two even integers is even"* and emits a typed `ProofOutline` AST: a chosen strategy (direct, induction, contradiction, case analysis, construction, contrapositive), an ordered list of steps with explicit justifications, dependency edges between steps, and an `open_subgoals` field for gaps the model could not close. The model produces the structure; deterministic Python renders it to Markdown or JSON.

## Why MiMo

- **Proof writing is reasoning, not generation.** Picking the right induction variable or noticing the contrapositive is shorter is the kind of step-by-step planning that reasoning-tuned models do well.
- **Validated structured output.** The Pydantic `ProofOutline` schema rejects malformed step graphs (missing justifications, dangling `depends_on` indices) before they reach the renderer.
- **Auditable gaps.** When the model can't justify a step, it's required to flag it as an `open_subgoal` instead of producing fluent-but-wrong prose. You see the gaps up front.

## Install

```bash
pip install proofsketch
```

Or from source:

```bash
git clone https://github.com/renma45/proofsketch && cd proofsketch
pip install -e ".[dev]"
```

## Configure

```bash
export PROOFSKETCH_API_KEY="<your-mimo-key>"
export PROOFSKETCH_BASE_URL="https://api.mimo.example/v1"
export PROOFSKETCH_MODEL="mimo-7b-rl"
```

## Usage

```bash
proofsketch "the sum of two even integers is even"

proofsketch "for any positive integer n, 1+2+...+n = n(n+1)/2" --format markdown

proofsketch "sqrt(2) is irrational" --format json
```

### As a library

```python
from proofsketch import sketch

outline = sketch("there are infinitely many primes")
print(outline.strategy)       # "contradiction"
print(len(outline.steps))     # 6
print(outline.has_gaps())     # False
print(outline.to_markdown())
```

## Example

```
$ proofsketch "the sum of two even integers is even"

Claim:    the sum of two even integers is even
Strategy: Direct
Confidence: 0.95

# Proof: the sum of two even integers is even

**Strategy:** Direct
**Confidence:** 0.95

## Assumptions
- Definition of even integer: n is even iff n = 2k for some integer k

## Steps
1. **[Given]** Let a and b be even integers
2. **[Definition]** a = 2j for some integer j
   _Justification:_ definition of even
   _Depends on:_ steps 1
3. **[Definition]** b = 2k for some integer k
   _Justification:_ definition of even
   _Depends on:_ steps 1
4. **[Lemma]** a + b = 2j + 2k = 2(j + k)
   _Justification:_ algebra (distributive law)
   _Depends on:_ steps 2, 3
5. **[Conclusion]** a + b is even
   _Justification:_ definition of even, since j+k is an integer
   _Depends on:_ steps 4

## Conclusion
The sum of two even integers is even.
```

## Comparison

| Tool             | Structured AST | Strategy choice | Open-subgoal flagging | Justifications |
|------------------|:--------------:|:---------------:|:---------------------:|:--------------:|
| GPT-4 freeform   |       ✗        |        ✓        |          ~            |       ~        |
| Lean / Coq       |       ✓        |       N/A       |          ✓            |       ✓        |
| **proofsketch**  |       ✓        |        ✓        |          ✓            |       ✓        |

`proofsketch` is not a proof checker. The model can be wrong. The schema makes wrongness easier to spot — gaps are explicit, not hidden under fluent prose.

## Roadmap

- [x] Direct, contradiction, induction, case analysis, construction, contrapositive strategies
- [x] Markdown renderer
- [x] JSON renderer
- [ ] Lean 4 stub renderer (each step → `sorry`-filled tactic)
- [ ] Step dependency graph visualization (DOT / Mermaid)
- [ ] Adversarial check pass: re-prompt with "find the flaw" and merge findings into `open_subgoals`

## Development

```bash
pip install -e ".[dev]"
ruff check src tests
pytest -ra
```

## License

MIT — see [LICENSE](LICENSE).

## Acknowledgements

Built around [Xiaomi MiMo](https://huggingface.co/XiaomiMiMo) reasoning models. The hybrid LLM-emits-AST + deterministic-renderer pattern keeps the proof structure inspectable.
