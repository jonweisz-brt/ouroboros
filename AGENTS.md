# Ouroboros for Devin

Ouroboros is a specification-first workflow for Devin.

Core loop:
- Interview -> Seed -> Run -> Evaluate
- Evolve when the spec still needs another generation
- Use Ralph mode when the user wants the loop to continue until verified or genuinely blocked

When to use the workflow:
- Large, ambiguous, or high-risk work should move through the full loop
- Small, obvious fixes can go straight to implementation
- If the request is unclear, clarify before coding instead of guessing

Seed conventions:
- Canonical seed files live in `seeds/`
- Use `templates/seed-template.yaml` as the schema reference
- Treat `acceptance_criteria` as the execution contract
- A good seed includes `goal`, `constraints`, `acceptance_criteria`, `ontology_schema`, `evaluation_principles`, `exit_conditions`, and `metadata`

Preferred Devin skills:
- `/ooo` or `/ooo-welcome` for onboarding and routing
- `/ooo-interview` to reduce ambiguity before implementation
- `/ooo-seed` to synthesize or update a seed file
- `/ooo-run` to implement from a seed
- `/ooo-evaluate` to verify current work against a seed
- `/ooo-status` to report progress and drift
- `/ooo-evolve` to create the next seed iteration
- `/ooo-unstuck` for lateral-thinking interventions
- `/ooo-ralph` for persistent implementation loops
- `/ooo-qa` for final go/no-go judgment
- `/ooo-help` for the full reference

Devin-specific rules:
- Prefer the `.devin/skills/` bundle in this repo
- Ignore archived legacy assets in `archive/claude-legacy/` unless the user explicitly asks for migration or compatibility work
- Do not rely on archived plugin-only primitives such as `AskUserQuestion` or `ToolSearch`
- Hooks are not available in Devin for Terminal yet; express hook-like behavior through skills, `AGENTS.md`, and normal tool usage

Execution guidance:
- When running from a seed, restate the goal, constraints, and acceptance criteria before coding
- If the seed is contradictory or still too ambiguous, stop and clarify instead of inventing requirements
- End evaluations with a pass/fail checklist against acceptance criteria and call out drift, risks, and missing evidence

Verification:
- Run the full unit suite with `uv run pytest tests/unit`
