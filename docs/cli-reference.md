# CLI Reference

Ouroboros now exposes two interfaces:

1. **Devin skills** - the primary interface
2. **Optional Python CLI** - auxiliary tools for seeds, MCP, and TUI

## Devin Skills

Use these inside Devin:

| Command | Purpose |
|---------|---------|
| `/ooo` | Welcome and routing |
| `/ooo-welcome` | Explicit onboarding |
| `/ooo-setup` | Verify local bundle setup |
| `/ooo-interview` | Reduce ambiguity |
| `/ooo-seed` | Create or update a persistent seed |
| `/ooo-run` | Implement from a seed |
| `/ooo-evaluate` | Verify work against a seed |
| `/ooo-status` | Report progress and drift |
| `/ooo-evolve` | Produce the next seed generation |
| `/ooo-unstuck` | Lateral-thinking intervention |
| `/ooo-ralph` | Persistent loop until verified or blocked |
| `/ooo-qa` | Final ship/no-ship judgment |
| `/ooo-cancel` | Safely unwind a workflow |
| `/ooo-tutorial` | Guided walkthrough |
| `/ooo-help` | Reference guide |
| `/ooo-update` | Refresh the bundle |

## Optional Python CLI

If you install the package, these commands remain available:

```bash
uv run ouroboros init "Build a task management CLI"
uv run ouroboros monitor
uv run ouroboros mcp serve
uv run ouroboros status --help
```

Use the Python CLI only when you specifically want the optional backend
features. It is not required for the Devin skill hierarchy.
