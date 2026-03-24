# Architecture

The active Ouroboros architecture has two layers:

## 1. Devin-Native Harness

This is the primary interface for the project.

- `AGENTS.md` provides always-on instructions
- `.devin/skills/` provides slash-command workflows
- `templates/seed-template.yaml` defines the canonical seed shape
- `seeds/` stores persistent specifications

Core workflow:

```text
Interview -> Seed -> Run -> Evaluate -> Evolve
```

In this mode, Devin itself is the execution engine. The skills encode the
workflow policy; they do not require a separate backend to function.

## 2. Optional Python Backend

The repository also contains a Python package under `src/ouroboros/` with:

- seed/interview logic
- optional CLI commands
- optional MCP server
- optional TUI monitor
- legacy execution/orchestration code

This backend is **not required** for the Devin skill hierarchy itself. It is
only needed if you want to use the Python CLI, MCP server, or TUI features.

## Legacy Archive

Historical plugin assets and superseded docs live in:

```text
archive/claude-legacy/
```

That archive exists for migration and reference work only.
