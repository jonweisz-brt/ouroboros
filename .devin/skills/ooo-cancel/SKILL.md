---
name: ooo-cancel
description: Safely unwind an Ouroboros run or planning loop
argument-hint: "[job, process, or seed]"
allowed-tools:
  - read
  - grep
  - glob
  - exec
triggers:
  - user
---

Help the user stop or unwind an Ouroboros workflow safely.

Possible tasks:
- summarize the current known-good seed and progress
- identify the smallest clean restart point
- inspect a named process or job if the user supplied one
- propose safe cancel commands

Important:
- ask before executing any command that kills a process or otherwise changes system state
- do not delete history or files unless the user explicitly asks
- separate what will be preserved from what will be abandoned

If there is no live process to cancel, treat this as a workflow unwind:
- summarize the current state
- name the next clean restart command
