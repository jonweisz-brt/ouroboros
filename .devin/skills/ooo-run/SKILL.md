---
name: ooo-run
description: Implement directly from an Ouroboros seed inside Devin
argument-hint: "[seed-file]"
allowed-tools:
  - read
  - grep
  - glob
  - exec
  - edit
triggers:
  - user
---

Execute the Ouroboros run phase using Devin as the implementation engine.

Workflow:
1. Read the seed from `$1` or, if missing, find the most relevant file under `seeds/`.
2. If no seed exists, stop and recommend `/ooo-seed`.
3. Restate the seed's:
   - goal
   - constraints
   - acceptance criteria
4. If the seed is contradictory or still too ambiguous, stop and clarify before coding.
5. Make a plan for multi-step work.
6. Implement only what is needed to satisfy the seed.
7. Validate incrementally with the project's relevant tests, linters, or build commands.
8. Finish with an acceptance-criteria checklist and evidence for each item.

Execution rules:
- do not widen scope beyond the seed
- preserve existing project conventions
- add tests when they are the right way to prove acceptance criteria
- if blocked, explain the blocker in terms of the seed rather than guessing

Argument received: $ARGUMENTS
