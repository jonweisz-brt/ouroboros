# Ouroboros for Devin

This repository now ships a Devin-native skill bundle under `.devin/skills/`.

Treat `AGENTS.md` as the source of truth for active project instructions.

Important notes:
- Prefer the Devin skills in `.devin/skills/`
- Ignore legacy Claude-specific assets unless the user explicitly asks for Claude compatibility
- The old Claude plugin files are retained for reference and migration work, not as the primary runtime

Workflow:
- Interview -> Seed -> Run -> Evaluate
- Evolve when the spec needs another generation
- Use Ralph mode when the user wants persistent execution until verified or genuinely blocked

Seed conventions:
- Store persistent seed files in `seeds/`
- Use `templates/seed-template.yaml` as the schema reference
- Treat `acceptance_criteria` as the execution contract
