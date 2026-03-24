---
name: ooo-ralph
description: Persist until the seed is verified or a real blocker remains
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

Run Ralph mode: a persistent implementation loop.

Use Devin as the execution engine and keep iterating until one of these is true:
- every acceptance criterion in the seed is satisfied with evidence
- a real blocker remains that the user must resolve

Loop:
1. Read the seed from `$1` or the most relevant file in `seeds/`
2. Plan the remaining work
3. Implement the next highest-value change
4. Run the relevant checks
5. Re-evaluate against the seed
6. Repeat until complete or genuinely blocked

Rules:
- do not stop after partial success
- do not widen scope beyond the seed
- prefer small validated steps over large speculative edits
- when blocked, state the exact blocker, missing input, or missing permission

Finish with:
- final verdict
- acceptance-criteria checklist
- blockers, if any
