---
name: ooo-seed
description: Convert interview notes or requirements into a persistent seed file
argument-hint: "[topic or path]"
allowed-tools:
  - read
  - grep
  - glob
  - edit
triggers:
  - user
---

Create or update an Ouroboros seed.

Source material:
- use the current conversation first
- use `$ARGUMENTS` if it contains a topic, notes, or destination
- if information is still missing, ask a few targeted questions before drafting

Use `templates/seed-template.yaml` as the schema reference.

Seed requirements:
- `goal` is specific and outcome-focused
- `constraints` are concrete and testable
- `acceptance_criteria` are measurable
- `ontology_schema` captures the domain model that matters
- `evaluation_principles` reflect what quality means here
- `exit_conditions` make completion explicit
- `metadata.ambiguity_score` is an honest estimate from 0.0 to 1.0

Writing behavior:
- unless the user explicitly asks for inline-only output, save the seed to `seeds/<slug>.yaml`
- derive `<slug>` from the goal
- if a destination path is provided, use it instead

After drafting:
1. show the seed path
2. summarize the key decisions
3. recommend `/ooo-run` if the seed is ready
4. recommend `/ooo-interview` if ambiguity is still too high
