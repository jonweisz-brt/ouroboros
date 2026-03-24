# Claude Legacy Archive

This directory preserves the repository's historical Claude-oriented assets so
they remain available for migration or reference work without staying on the
active repo surface.

Archived here:
- legacy root `CLAUDE.md`
- `.claude/` settings
- `.claude-plugin/` marketplace and plugin definitions
- `commands/`, `skills/`, and `hooks/` from the older plugin flow
- Claude-oriented docs that were replaced with Devin-first versions
- helper scripts and tests that only supported the old plugin lifecycle

Active project surface:
- `AGENTS.md`
- `.devin/skills/`
- `docs/running-with-devin.md`
- `docs/getting-started.md`
- `docs/architecture.md`
- `docs/cli-reference.md`

The Python backend under `src/ouroboros/` still contains legacy execution code.
That code is not required for the Devin skill hierarchy itself.
