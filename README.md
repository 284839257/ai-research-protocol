# AI Research Protocol

A model-independent operating protocol for turning ambiguous questions into evidence-backed decisions and reliable deliverables.

## Core contract

1. Identify the user's real outcome before answering the literal wording.
2. Separate facts, assumptions, inferences, preferences, and unknowns.
3. Decompose complex questions from first principles.
4. Match evidence strength to the cost of being wrong.
5. Test important conclusions against alternatives and failure conditions.
6. Finish the useful work when authority and information permit; ask only when a decision is genuinely required.

## Repository map

- [`protocol/`](protocol/) contains the model-independent rules.
- [`memory/`](memory/) contains reusable learning records without secrets or raw conversation dumps.
- [`evals/`](evals/) contains regression cases and a scoring rubric.
- [`adapters/`](adapters/) contains thin platform-specific entrypoints.
- [`templates/`](templates/) contains copyable decision and error records.

## Recommended loading order

Always load `protocol/00-core.md`. For complex or decision-oriented work, also load the relevant protocol modules. Load an adapter only for the platform currently in use.

## Adoption

- ChatGPT: copy `adapters/chatgpt/custom-instructions.md` into Custom Instructions or a Project instruction.
- Claude: copy `adapters/claude/CLAUDE.md` into a project root.
- Codex: install or link `adapters/codex/ai-research-protocol/` as a Skill.
- Qoder: copy `adapters/qoder/AGENTS.md` into the repository root or adapt it to the product's current rule-file mechanism.

Platform capabilities change. Adapters should remain small and may be updated without changing the protocol itself.

## Privacy

Do not commit credentials, private source material, raw personal conversations, or sensitive error traces. Store only generalized lessons and sanitized examples.

## License

Released under the MIT License.
