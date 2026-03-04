---
name: execute
description: Read a plan file and fully implement it end-to-end, running all validations before reporting done. Use this skill whenever the user asks to execute a plan, implement a plan file, run a plan, carry out a plan, or references a .md plan file they want implemented. Also triggers when the user says "implement this" and points to a plan document.
---

# Execute

Read, understand, and fully implement a plan file without stopping until every task is complete and all validations pass.

## Argument

Plan file path: `$ARGUMENTS`

## Steps

### 1. Read and Understand the Plan

Read the plan file completely:
```
@$ARGUMENTS
```

Then read every reference file and documentation link listed in the plan's **CONTEXT REFERENCES** section. Don't skip these — they explain the patterns and conventions to follow.

### 2. Think and Create Todos

Before writing a single line of code:
- Think hard about the plan and identify any ambiguities or risks
- Break the plan into atomic, ordered tasks using the TodoWrite tool
- Each task should be independently testable

### 3. Implement in Full

Work through every task in dependency order. For each task:
- Implement it completely
- Run its validation command immediately after
- Mark it done only when the validation passes
- Do not move on if a validation fails — fix it first

Do not stop for confirmation or check-ins. The goal is a complete, working implementation.

### 4. Run All Validations

After all tasks are done, run the full validation suite:

```bash
uv run pytest -v
uv run mypy app/
uv run pyright app/
uv run ruff check .
```

Then start the server and run e2e checks with curl:
```bash
uv run uvicorn app.main:app --host 0.0.0.0 --port 8123 &
sleep 3
curl -s http://localhost:8123/health | python3 -m json.tool
# Run any feature-specific curl tests from the plan
lsof -ti:8123 | xargs kill -9 2>/dev/null || true
```

Fix any failures before reporting done.

## Completion Report

When everything passes, report back:

- **Files added**: list of new files created
- **Files modified**: list of changed files
- **Lines changed**: total insertions + deletions
- **Validations**: confirm each passed (tests, mypy, pyright, ruff, server, e2e)

Do not report completion unless all validations actually passed.
