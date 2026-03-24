---
name: ooo-update
description: Explain how to refresh the Devin-native Ouroboros bundle
allowed-tools:
  - read
  - grep
  - glob
  - exec
triggers:
  - user
---

Help the user update or refresh the Devin-native Ouroboros bundle.

What to cover:
- current repo version signals such as `pyproject.toml`, git status, and the latest local commit
- whether the local `.devin/` bundle differs from what the user expects
- exact copy or symlink commands to move `.devin/` and `AGENTS.md` into another project

Rules:
- do not use the network without explicit approval
- do not pull, clone, or overwrite files without explicit approval
- if the user wants to update from upstream, give the exact commands first and wait if they would change history or fetch remote state

Keep the answer practical and command-oriented.
