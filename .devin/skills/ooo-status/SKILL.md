---
name: ooo-status
description: Report progress and drift against the current seed
argument-hint: "[seed-file]"
allowed-tools:
  - read
  - grep
  - glob
  - exec
triggers:
  - user
---

Summarize the current state of work against an Ouroboros seed.

Do not edit code in this skill.

Use the seed from `$1` or the most relevant file under `seeds/`.

Report:
- overall progress
- which acceptance criteria look done, in progress, or not started
- drift risk: low, medium, or high
- the main blockers or uncertainties
- the best next command:
  - `/ooo-run`
  - `/ooo-evaluate`
  - `/ooo-interview`
  - `/ooo-evolve`

For drift, compare the current implementation and worktree to the seed's goal,
constraints, and ontology. Call out scope creep or missing essentials explicitly.
