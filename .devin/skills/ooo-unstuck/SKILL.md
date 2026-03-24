---
name: ooo-unstuck
description: Break through stagnation with lateral-thinking personas
argument-hint: "[problem or persona]"
allowed-tools:
  - read
  - grep
  - glob
triggers:
  - user
---

Use Ouroboros lateral thinking to unblock the user.

Available personas:
- contrarian: challenge the core assumption
- hacker: find the shortest path that still teaches something
- simplifier: cut to the smallest viable scope
- researcher: stop coding and gather evidence first
- architect: question the structure, not just the symptom

Method:
1. If the user named a persona, use it.
2. Otherwise choose the best persona for the problem.
3. If relevant, inspect the codebase first so the advice is grounded.
4. Return:
   - the hidden assumption
   - 3 sharp questions
   - 3 candidate moves
   - one recommended next move

Do not start implementing unless the user explicitly asks to switch back into execution.
