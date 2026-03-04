# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

**Paddy** — OpenAI-compatible AI agent for Obsidian CoPilot using FastAPI + Pydantic AI, UV, Ruff + MyPy (strict type safety), Structlog (AI-optimized logging), and vertical slice architecture. Python 3.11+.

## Core Principles

**KISS** (Keep It Simple, Stupid)

- Prefer simple, readable solutions over clever abstractions

**YAGNI** (You Aren't Gonna Need It)

- Don't build features until they're actually needed

**Vertical Slice Architecture**

- Each feature owns its tools, schemas, routes, and business logic
- Features live in `features/` (e.g., `features/vault_query/`, `features/chat/`)
- Shared utilities go in `shared/` only when used by 3+ features
- Core infrastructure (`core/`) is shared across all features

**Type Safety (CRITICAL)**

- Strict type checking enforced (MyPy in strict mode)
- All functions, methods, and variables MUST have type annotations
- Zero type suppressions allowed
- No `Any` types without explicit justification

**AI-Optimized Patterns**

- Structured logging: descriptive `snake_case` event names answering "what happened?"
  - Good: `tool_execution_started`, `vault_file_read_completed`, `api_request_failed`
  - Bad: `connected`, `done`, `processing`, `success`
- Include `fix_suggestion` in error logs for AI self-correction
- Request correlation: all logs include `correlation_id` via context vars

## Essential Commands

### Development

```bash
# Start development server (port 8030)
uv run uvicorn main:app --host 0.0.0.0 --port 8030 --reload
```

### Testing

```bash
# Run all tests
uv run pytest tests/ -v

# Run unit tests only
uv run pytest tests/ -m unit

# Run integration tests only
uv run pytest tests/ -m integration
```

### Type Checking & Linting (must be green)

```bash
# MyPy (strict mode)
uv run mypy .

# Check linting
uv run ruff check .

# Auto-fix & format
uv run ruff check --fix . && uv run ruff format .
```

### Docker

```bash
# Build and start all services
docker-compose up -d --build

# View app logs
docker-compose logs -f paddy

# Stop all services
docker-compose down
```

## Architecture

### Directory Structure

```
project-root/
├── main.py                 # FastAPI application entry point
├── core/                   # Infrastructure (agent, config, dependencies, lifespan)
│   ├── agent.py            # Single Pydantic AI agent instance
│   ├── config.py           # Settings (pydantic-settings)
│   ├── dependencies.py     # Agent dependencies
│   └── lifespan.py         # FastAPI startup/shutdown
├── shared/                 # Shared utilities
│   ├── vault/
│   │   ├── manager.py      # VaultManager class
│   │   └── models.py       # Vault domain models
│   └── openai_adapter.py   # OpenAI format conversion
└── features/               # Vertical slices (tools + routes)
    ├── chat/               # routes.py, models.py
    ├── vault_query/        # tools.py, models.py
    ├── vault_context/      # tools.py, models.py
    └── vault_management/   # tools.py, models.py
```

### Agent

**Pydantic AI Setup**

- Single agent instance in `core/agent.py`
- Tools register via `@agent.tool` decorators, imported as side effects in `main.py`
- Example: `vault_agent = Agent('gpt-4o', provider=GitHubProvider(), deps_type=VaultDependencies)`

**Tool Registration Flow**

```python
# core/agent.py — define agent
from pydantic_ai.providers.github import GitHubProvider
vault_agent = Agent('gpt-4o', provider=GitHubProvider(), deps_type=VaultDependencies)

# features/vault_query/tools.py — register tools
from core.agent import vault_agent

@vault_agent.tool
async def obsidian_query_vault(...): ...

# main.py — import to register (side effect)
import features.vault_query.tools  # noqa: F401
```

**OpenAI Compatibility Layer**

- `POST /v1/chat/completions` accepts OpenAI format; adapter converts to/from Pydantic AI
- Enables Obsidian Copilot plugin integration

### Logging

**Philosophy:** Logs are optimized for AI agent consumption. Include enough context for an LLM to understand and fix issues without human intervention.

**Structured Logging (structlog)**

- Logger: `from shared.logging import get_logger; logger = get_logger(__name__)`
- Always use structured kwargs — never string formatting:

```python
logger.info("tool_execution_started", tool=name, params=params)  # ✅
logger.info(f"Tool {name} started")                               # ❌
```

**MUST:**

- Use `logger.exception()` in except blocks (captures full stack trace automatically)
- Include context: `correlation_id`, `duration_ms`, `fix_suggestion` for errors
- Mask sensitive data: `api_key[:8] + "..."`
- Use appropriate levels: `debug` (diagnostics), `info` (operations), `warning` (recoverable), `error` (non-fatal), `exception` (in except blocks)

**SHOULD:**

- Log entry/exit for complex operations with relevant metadata
- Log state transitions (`old_state`, `new_state`)
- Log external API calls: provider, endpoint, status, `duration_ms`, tokens
- Use `bind_context()` for request-scoped data (middleware handles automatically)

**DO NOT:**

- Log sensitive data (passwords, API keys, tokens)
- Use string formatting in log calls
- Spam logs in loops — log batch summaries instead
- Silently catch exceptions — always log or re-raise

**Common Patterns:**

```python
logger.info("tool_execution_started", tool=name, params=params)
try:
    result = await tool.execute(params)
    logger.info("tool_execution_completed", tool=name, duration_ms=duration)
except ToolError:
    logger.exception("tool_execution_failed", tool=name, retry_count=count,
                     fix_suggestion="Check tool parameters or retry with different values")
    raise
```

### Documentation Style

**Use Google-style docstrings** for all functions, classes, and modules:

```python
def process_request(user_id: str, query: str) -> dict[str, Any]:
    """Process a user request and return results.

    Args:
        user_id: Unique identifier for the user.
        query: The search query string.

    Returns:
        Dictionary containing results and metadata.

    Raises:
        ValueError: If query is empty or invalid.
        ProcessingError: If processing fails after retries.
    """
```

### Tool Docstrings for Agents

**Critical Difference:** Tool docstrings are read by LLMs during tool selection. They must guide the agent to choose the RIGHT tool, use it EFFICIENTLY, and compose tools into workflows.

Standard Google-style docstrings document **what code does** for human developers.
Agent tool docstrings guide **when to use the tool and how** for LLM reasoning.

**Key Principles:**

1. **Guide Tool Selection** — Agent must choose this tool over alternatives
2. **Prevent Token Waste** — Steer toward efficient parameter choices
3. **Enable Composition** — Show how tool fits into multi-step workflows
4. **Set Expectations** — Explain performance characteristics and limitations
5. **Provide Examples** — Concrete usage with realistic data

### Configuration

- Environment variables via Pydantic Settings (`core/config.py`)
- Required: `GITHUB_API_KEY`, `GITHUB_MODELS_MODEL`, `OBSIDIAN_VAULT_PATH`, `API_KEY`
- Optional: `API_HOST` (default `0.0.0.0`), `API_PORT` (default `8000`), `ALLOWED_ORIGINS`
- Copy `.env.example` to `.env` for local development
- Settings singleton: `get_settings()` from `core.config`

## Development Guidelines

**When Creating New Features**

1. Create feature directory under `features/` (e.g., `features/vault_query/`)
2. Structure: `tools.py`, `models.py` (and `routes.py` if API endpoints needed)
3. Register tools: import feature module in `main.py` as side effect
4. Follow logging pattern: `feature_action_started`, `feature_action_completed`, `feature_action_failed`
5. Mirror source in tests: `features/vault_query/tools.py` → `tests/features/vault_query/test_tools.py`

**Type Checking**

- Run MyPy before committing
- No type suppressions (`# type: ignore`) unless absolutely necessary
- Document suppressions with inline comments explaining why

**Testing**

- Tests mirror the source directory structure — every source file MUST have a corresponding test file
- Use `@pytest.mark.unit` for isolated component tests (no external dependencies)
- Use `@pytest.mark.integration` for tests using real vault/file system operations
- Place full-stack integration tests in `tests/integration/`

**API Patterns**

- OpenAI compatibility: `POST /v1/chat/completions`
- Authentication: `Authorization: Bearer <API_KEY>` header validation on all requests
- CORS: configured for Obsidian (`app://obsidian.md`, `capacitor://localhost`)
- Error responses: clear, actionable messages with enough context to self-correct

**Logging Best Practices**

- Start action: `logger.info("feature_action_started", **context)`
- Success: `logger.info("feature_action_completed", duration_ms=elapsed, **context)`
- Failure: `logger.exception("feature_action_failed", error=str(e), fix_suggestion="...", **context)`
- Include context: IDs, durations, error details
- Avoid generic events like `processing` or `handling`
