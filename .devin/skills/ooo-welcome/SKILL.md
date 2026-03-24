---
name: ooo-welcome
description: Onboard a user into the Ouroboros workflow
argument-hint: "[topic]"
allowed-tools:
  - read
  - grep
  - glob
triggers:
  - user
---

Welcome the user to the Devin-native Ouroboros workflow.

Explain, briefly:
- Ouroboros is specification-first development
- the default loop is interview -> seed -> run -> evaluate
- `seeds/` stores persistent specs
- `templates/seed-template.yaml` is the schema reference

Then pick the best next step:
- `/ooo-interview` for unclear ideas
- `/ooo-seed` for drafting a spec
- `/ooo-run` for execution from a seed
- `/ooo-help` for the command reference
- `/ooo-tutorial` for a guided walkthrough

If `$ARGUMENTS` contains a project idea, adapt the onboarding to that idea.

Ask one focused question or recommend one next command, not both.
