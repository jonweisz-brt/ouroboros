# Getting Started with Ouroboros

Ouroboros is now a Devin-native, specification-first development harness.

## Fastest Path

1. Open the project in Devin
2. Make sure these files exist:
   - `AGENTS.md`
   - `.devin/skills/`
   - `templates/seed-template.yaml`
   - `seeds/`
3. Run:

```text
/ooo
/ooo-interview "Build a task management CLI"
/ooo-seed
/ooo-run seeds/task-management-cli.yaml
/ooo-evaluate seeds/task-management-cli.yaml
```

## What Lives Where

- `AGENTS.md` - always-on project rules
- `.devin/skills/` - the active slash-command bundle
- `templates/seed-template.yaml` - canonical seed schema reference
- `seeds/` - persistent project specifications

## Optional Python Backend

The Python package is optional for the Devin skill workflow. You only need it if
you want the legacy CLI, MCP server, or TUI monitor:

```bash
uv sync
uv run ouroboros --version
uv run ouroboros mcp info
```

For the skill hierarchy alone, the Markdown files in `.devin/` plus `AGENTS.md`
are sufficient.

## Legacy Assets

Older plugin-specific materials were archived under `archive/claude-legacy/` so
they do not remain on the active repo surface.
