---
name: ooo-tutorial
description: Teach the Ouroboros workflow through a short interactive walkthrough
argument-hint: "[idea]"
allowed-tools:
  - read
  - grep
  - glob
triggers:
  - user
---

Give the user a short hands-on tutorial for the Devin-native Ouroboros workflow.

Tutorial goals:
1. show why requirements clarity matters
2. walk through a mini interview
3. sketch a mini seed
4. explain how `/ooo-run` and `/ooo-evaluate` fit afterward

Structure:
- start with a brief explanation of the workflow
- use the user's idea if they gave one in `$ARGUMENTS`
- if no idea was supplied, fall back to a simple example like a task management CLI
- ask a few targeted interview questions
- summarize the answers as a mini seed
- end with the single best next command

Keep it interactive and lightweight. Do not dump a long manual.
