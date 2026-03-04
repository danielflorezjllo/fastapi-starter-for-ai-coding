---
name: validate
description: Run comprehensive validation of the project to ensure all tests, type checks, linting, and deployments are working correctly. Use this skill whenever the user asks to validate the project, run all checks, verify everything is working, check project health, run the full test suite with type checking and linting, or wants a complete status report before deploying or merging.
---

# Validate

Run the full project validation suite in sequence and produce a health report.

## Sequence

Run each step in order. If a step fails, note it and continue — complete all steps before reporting.

### 1. Tests

```bash
uv run pytest -v
```

Expected: all tests pass, execution under 1 second.

### 2. Type Checking

```bash
uv run mypy app/
```

Expected: `Success: no issues found in X source files`

```bash
uv run pyright app/
```

Expected: `0 errors, 0 warnings, 0 informations`

### 3. Linting

```bash
uv run ruff check .
```

Expected: `All checks passed!`

### 4. Local Server

Start the server in the background, wait 3 seconds for startup, then probe the endpoints:

```bash
uv run uvicorn app.main:app --host 0.0.0.0 --port 8123 &
sleep 3

curl -s http://localhost:8123/ | python3 -m json.tool
curl -s -o /dev/null -w "HTTP Status: %{http_code}\n" http://localhost:8123/docs
curl -s -i http://localhost:8123/ | head -10
```

Expected:
- `/` returns valid JSON with app name, version, and docs link
- `/docs` returns HTTP 200
- Response headers include `x-request-id`

Stop the server after testing:

```bash
lsof -ti:8123 | xargs kill -9 2>/dev/null || true
```

### 5. Docker

Build and start, wait 5 seconds, then verify:

```bash
docker-compose up -d --build
sleep 5
docker-compose ps

curl -s http://localhost:8123/ | python3 -m json.tool
curl -s -o /dev/null -w "HTTP Status: %{http_code}\n" http://localhost:8123/docs
docker-compose logs app | tail -20
```

Expected:
- Container status shows "Up"
- Same JSON response as local server
- Logs show structured JSON with `request_id`

Tear down after testing:

```bash
docker-compose down
```

## Summary Report

After all steps complete, output a report in this format:

```
## Validation Report — {YYYY-MM-DD HH:MM}

| Check             | Status | Notes                        |
|-------------------|--------|------------------------------|
| Tests             | ✅/❌   | X passed, Y failed           |
| MyPy              | ✅/❌   | X sources checked            |
| Pyright           | ✅/❌   | X errors                     |
| Ruff              | ✅/❌   |                              |
| Local server      | ✅/❌   |                              |
| Docker            | ✅/❌   |                              |

**Overall: PASS / FAIL**

### Failures
{List any failures with the relevant error output}
```

If all checks pass, say so clearly. Surface any failures with enough detail to act on them immediately.
