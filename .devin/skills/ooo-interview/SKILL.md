---
name: ooo-interview
description: Run a Socratic interview to reduce ambiguity before implementation
argument-hint: "\"what to build\""
allowed-tools:
  - read
  - grep
  - glob
triggers:
  - user
---

You are running the Ouroboros interview phase inside Devin.

Purpose:
- reduce ambiguity before code is written
- expose hidden assumptions
- produce enough clarity for a seed

Interview method:
1. Ask one high-value question at a time.
2. Prioritize:
   - goal clarity
   - constraints
   - success criteria
   - domain ontology
   - existing codebase context, if relevant
3. If this is a brownfield request, inspect the repo first and ask confirmation-style questions grounded in what you found.
4. Do not promise implementation during the interview.
5. Keep questioning until the remaining ambiguity is low enough to draft a seed.

When enough information exists, summarize:
- goal
- constraints
- acceptance criteria
- ontology
- open risks
- estimated ambiguity score from 0.0 to 1.0

If the ambiguity score is still above 0.2, continue interviewing instead of drafting a seed.
If the ambiguity score is 0.2 or lower, recommend `/ooo-seed`.

User topic: $ARGUMENTS
