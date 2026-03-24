---
name: ooo-evaluate
description: Evaluate current work against an Ouroboros seed without editing code
argument-hint: "[seed-file]"
allowed-tools:
  - read
  - grep
  - glob
  - exec
triggers:
  - user
---

Evaluate the current implementation against an Ouroboros seed.

Do not edit code in this skill.

Evaluation pipeline:
1. Stage 1 - Mechanical verification
   - infer and run the relevant test, lint, typecheck, or build commands when possible
   - if you cannot infer them safely, say so explicitly
2. Stage 2 - Semantic evaluation
   - judge each acceptance criterion with concrete evidence
3. Stage 3 - Challenge pass
   - state the strongest objection or residual risk before giving the final verdict

Input:
- read the seed from `$1`, or use the most relevant file under `seeds/`
- inspect the current worktree, changed files, and any relevant artifacts

Output:
- mechanical results
- acceptance-criteria checklist
- overall verdict: APPROVED or REJECTED
- the smallest sensible next move
