# CLI Usage Guide

This guide covers the **optional** Python CLI, not the main Devin skill flow.

## When to Use the Python CLI

Use it when you want:
- the optional TUI monitor
- the optional MCP server
- seed generation outside Devin
- direct Python-side inspection or automation

## Common Commands

```bash
uv run ouroboros init "Build a REST API"
uv run ouroboros run seed.yaml
uv run ouroboros monitor
uv run ouroboros mcp info
uv run ouroboros mcp serve
```

## Recommended Split

- Use Devin skills for day-to-day workflow execution
- Use the Python CLI only for backend-specific utilities

If you only need the spec-driven harness, you can ignore the Python CLI
entirely.
