---
name: ooo-setup
description: Verify or install the Devin-native Ouroboros bundle
argument-hint: "[local|global]"
allowed-tools:
  - read
  - grep
  - glob
  - exec
  - edit
triggers:
  - user
---

Set up or verify the Devin-native Ouroboros bundle.

Default behavior:
1. Check for:
   - `AGENTS.md`
   - `.devin/config.json`
   - `.devin/skills/`
   - `templates/seed-template.yaml`
   - `seeds/`
2. Report what is present and what is missing.
3. If the project is missing `seeds/`, create it only if the user clearly wants local setup changes.
4. If the user wants a global install, explain how to copy or symlink the skill directories into `~/.config/devin/skills/`, but do not modify global config without explicit approval.
5. If `devin` is available, optionally run `devin skills list` and summarize whether the `/ooo*` skills are visible.

Important:
- Do not enable the legacy Claude backend unless the user explicitly asks for Claude compatibility.
- Do not modify `~/.config/devin/` without explicit approval.
- Keep the output practical: current status, missing pieces, exact next command.
