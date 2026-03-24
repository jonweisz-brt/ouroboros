# Common Workflows

## 1. Start From a Vague Idea

Inside Devin:

```text
/ooo-interview "Build a task management CLI"
/ooo-seed
```

## 2. Implement From an Existing Spec

```text
/ooo-run seeds/task-management-cli.yaml
```

## 3. Verify Current Work

```text
/ooo-evaluate seeds/task-management-cli.yaml
```

## 4. Check Progress and Drift

```text
/ooo-status seeds/task-management-cli.yaml
```

## 5. Evolve the Spec

```text
/ooo-evolve seeds/task-management-cli.yaml
```

## 6. Use Optional Backend Utilities

If you need the Python-side tools:

```bash
uv run ouroboros monitor
uv run ouroboros mcp serve
```

These utilities are optional and separate from the Devin skill hierarchy.
