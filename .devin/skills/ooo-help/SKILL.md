---
name: ooo-help
description: Show the Devin-native Ouroboros command reference
allowed-tools:
  - read
  - grep
  - glob
triggers:
  - user
---

Provide a concise reference for the Devin-native Ouroboros workflow.

Include:
- the core loop: interview -> seed -> run -> evaluate -> evolve
- where seeds live: `seeds/`
- the schema reference: `templates/seed-template.yaml`
- the command mapping:
  - `/ooo`
  - `/ooo-welcome`
  - `/ooo-setup`
  - `/ooo-interview`
  - `/ooo-seed`
  - `/ooo-run`
  - `/ooo-evaluate`
  - `/ooo-status`
  - `/ooo-evolve`
  - `/ooo-unstuck`
  - `/ooo-ralph`
  - `/ooo-qa`
  - `/ooo-cancel`
  - `/ooo-tutorial`
  - `/ooo-update`

For each command, give a one-line purpose.

If the user also shared a project goal, end by recommending the single best next command for that goal.
