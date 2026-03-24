# Running Ouroboros with Devin

Ouroboros now includes a Devin-native skill bundle under `.devin/`.

This conversion focuses on using Devin itself as the execution engine for the
spec-driven workflow. Older plugin assets are archived under
`archive/claude-legacy/`, but Devin should use the `.devin/skills/` bundle and
`AGENTS.md`.

## Quick Start

1. Open this repository in Devin, or copy `.devin/` and `AGENTS.md` into the
   project where you want the harness.
2. Start Devin in that project root.
3. Use the slash skills:

```text
/ooo
/ooo-interview "Build a task management CLI"
/ooo-seed
/ooo-run seeds/task-cli.yaml
/ooo-evaluate seeds/task-cli.yaml
```

## Skill Mapping

Legacy Claude command -> Devin skill:

| Legacy | Devin |
|--------|-------|
| `ooo` | `/ooo` |
| `ooo welcome` | `/ooo-welcome` |
| `ooo setup` | `/ooo-setup` |
| `ooo interview` | `/ooo-interview` |
| `ooo seed` | `/ooo-seed` |
| `ooo run` | `/ooo-run` |
| `ooo evaluate` | `/ooo-evaluate` |
| `ooo status` | `/ooo-status` |
| `ooo evolve` | `/ooo-evolve` |
| `ooo unstuck` | `/ooo-unstuck` |
| `ooo ralph` | `/ooo-ralph` |
| `ooo qa` | `/ooo-qa` |
| `ooo cancel` | `/ooo-cancel` |
| `ooo tutorial` | `/ooo-tutorial` |
| `ooo help` | `/ooo-help` |
| `ooo update` | `/ooo-update` |

## Workflow

Recommended path:

1. `/ooo-interview` - reduce ambiguity
2. `/ooo-seed` - create a persistent seed in `seeds/`
3. `/ooo-run` - implement against the seed
4. `/ooo-evaluate` - verify against the acceptance criteria
5. `/ooo-evolve` - create the next seed iteration if needed

Use `/ooo-ralph` when you want Devin to keep looping until the seed is
verified or a real blocker remains.

## Seed Files

Persistent seeds live in `seeds/`. Use `templates/seed-template.yaml` as the
canonical schema reference.

The most important fields are:
- `goal`
- `constraints`
- `acceptance_criteria`
- `ontology_schema`
- `evaluation_principles`
- `exit_conditions`
- `metadata.ambiguity_score`

## Important Limitations

- Devin for Terminal does not currently support native hooks, so the old Claude
  hook behavior is not auto-ported.
- The legacy Python/MCP runtime in this repo is still Claude-oriented in parts.
  The Devin conversion therefore uses Devin-native skills for interviewing,
  planning, implementation, and evaluation instead of auto-wiring the old
  Claude execution backend.
