---
name: ooo-evolve
description: Create the next generation of a seed from current findings
argument-hint: "[seed-file or topic]"
allowed-tools:
  - read
  - grep
  - glob
  - edit
  - exec
triggers:
  - user
---

Run the Ouroboros evolve phase in a Devin-native way.

Default mode:
1. Start from the current seed, the latest implementation state, and any recent evaluation.
2. Preserve what is working.
3. Tighten ambiguous acceptance criteria.
4. Remove wasted scope.
5. Add missing constraints or ontology details.
6. Produce a next-generation seed.

Behavior:
- if the user provides a seed path, use it
- otherwise use the most relevant seed under `seeds/`
- unless the user asks for inline-only output, write the next version to `seeds/<slug>.next.yaml`

Special cases:
- if the user asks for status, compare the most relevant seed revisions and summarize convergence or churn
- if the user asks to rewind, use the requested earlier seed as the new baseline and create a branched next seed instead of overwriting history

End with:
- what changed in the seed
- why it changed
- whether the next best move is `/ooo-run` or another `/ooo-interview`
