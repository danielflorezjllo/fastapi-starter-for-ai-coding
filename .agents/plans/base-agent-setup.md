# Feature: Base Agent Setup

> The following plan should be complete, but validate documentation and codebase patterns
> before implementing. Pay special attention to naming of existing utils, types, and models.

## Feature Description

Set up the foundational Pydantic AI agent as a module-level singleton in a new `app/core/agents/` package, with strict typing, structured logging, config integration (GitHub Models API via `GitHubProvider`), and a simple chat endpoint for testing. This also includes creating a root-level `conftest.py` for proper pytest setup.

The agent uses `gpt-5-mini` via GitHub Models (note: `gpt-5-3` does not exist on GitHub Models; `gpt-5-mini` is the closest lightweight GPT-5 variant available — alternatives: `gpt-5`, `gpt-5-nano`, `gpt-5-chat`). The model is configurable via `GITHUB_MODELS_MODEL` env var.

## User Story

As a developer
I want a working Pydantic AI agent with a test endpoint
So that I can verify the agent works and build features on top of it

## Problem Statement

The codebase has core infrastructure (config, logging, middleware, database) but no AI agent setup. We need the foundational agent singleton, typed schemas, config for GitHub Models API, and a testable endpoint before building feature tools.

## Solution Statement

Create `app/core/agents/` with the agent singleton and typed dependencies. Add `GITHUB_API_KEY` and `GITHUB_MODELS_MODEL` to Settings. Create a `features/chat/` vertical slice with a simple POST endpoint that sends a message to the agent and returns the response. Set up root-level conftest.py for project-wide test fixtures.

## Feature Metadata

**Feature Type**: New Capability
**Estimated Complexity**: Medium
**Primary Systems Affected**: `app/core/`, `app/features/chat/`, `conftest.py`, `.env.example`
**Dependencies**: `pydantic-ai[openai]` (new — includes GitHubProvider)

---

## CONTEXT REFERENCES

### Relevant Codebase Files — READ THESE BEFORE IMPLEMENTING

- `app/core/config.py` (full file) — Why: Settings pattern with `SettingsConfigDict`, `@lru_cache`, `get_settings()`. New fields must follow this exact pattern.
- `app/core/logging.py` (full file) — Why: `get_logger(__name__)` pattern and `setup_logging()` for structured logging. All new modules must use this.
- `app/core/middleware.py` (full file) — Why: Shows how existing modules use the logger: `logger = get_logger(__name__)` at module level.
- `app/core/exceptions.py` (full file) — Why: Pattern for custom exceptions with `cast(Any, ...)` workaround for FastAPI type issues.
- `app/core/health.py` (full file) — Why: Router pattern for new endpoints — `APIRouter(tags=[...])`, Google-style docstrings.
- `app/main.py` (full file) — Why: How routers are registered (`app.include_router`), lifespan pattern, module-level `settings = get_settings()`.
- `app/shared/schemas.py` (full file) — Why: Pydantic schema patterns with `BaseModel`, `Field`, type annotations.
- `app/core/tests/test_config.py` (full file) — Why: Test pattern for Settings — `patch.dict(os.environ, {...})`, `create_settings()` helper.
- `app/core/tests/test_middleware.py` (full file) — Why: Test pattern for endpoints — `TestClient`, fixtures, logger mocking.
- `app/tests/test_main.py` (full file) — Why: Test pattern for FastAPI app — `TestClient(app)` fixture, endpoint assertions.
- `.env.example` (full file) — Why: Environment variable documentation pattern.
- `pyproject.toml` (full file) — Why: Existing dependencies, tool config (ruff, mypy, pyright, pytest).
- `docs/logging-standard.md` — Why: Event naming taxonomy. Agent events use `agent.` domain prefix (e.g., `agent.lifecycle.initialized`, `agent.llm.call_started`).

### New Files to Create

- `app/core/agents/__init__.py` — package init (re-exports)
- `app/core/agents/agent.py` — agent singleton with GitHubProvider
- `app/core/agents/types.py` — typed dependencies dataclass, type aliases
- `app/core/agents/tests/__init__.py` — test package init
- `app/core/agents/tests/test_agent.py` — unit tests for agent setup
- `app/features/__init__.py` — features package init
- `app/features/chat/__init__.py` — chat feature package init
- `app/features/chat/routes.py` — chat endpoint
- `app/features/chat/schemas.py` — request/response schemas
- `app/features/chat/tests/__init__.py` — test package init
- `app/features/chat/tests/test_routes.py` — endpoint tests
- `conftest.py` — root-level pytest conftest

### Relevant Documentation — READ BEFORE IMPLEMENTING

- [Pydantic AI Agents](https://ai.pydantic.dev/agents/)
  - Section: Agent creation, `instructions` parameter, module-level singleton pattern
  - Why: Core pattern for agent setup
- [Pydantic AI Models — GitHub Models](https://ai.pydantic.dev/models/openai/)
  - Section: `GitHubProvider` — reads `GITHUB_API_KEY` env var, `base_url=https://models.github.ai/inference`
  - Why: Provider configuration
- [Pydantic AI Dependencies](https://ai.pydantic.dev/dependencies/)
  - Section: `@dataclass` dependency container, `RunContext[T]`
  - Why: Typed dependency injection pattern
- `docs/logging-standard.md`
  - Section: Agent Domain taxonomy (`agent.lifecycle.*`, `agent.llm.*`)
  - Why: Log event naming for agent operations
- `docs/mypy-standard.md`
  - Section: Strict mode, type annotation patterns
  - Why: All code must pass `uv run mypy .`
- `docs/pytest-standard.md`
  - Section: `asyncio_mode = "auto"`, marker conventions, conftest patterns
  - Why: Test structure and async test patterns
- `docs/ruff-standard.md`
  - Section: Per-file ignores for tests, import sorting with `known-first-party = ["app"]`
  - Why: Code style compliance

### Patterns to Follow

**Naming Conventions:**
- Modules: `snake_case.py`
- Classes: `PascalCase`
- Functions/variables: `snake_case`
- Logger events: `{domain}.{component}.{action}_{state}` (e.g., `agent.lifecycle.initialized`)
- Test files: `test_{module}.py` mirroring source structure

**Error Handling:**
```python
try:
    result = await operation()
    logger.info("agent.operation_completed", duration_ms=elapsed)
except SomeError:
    logger.exception("agent.operation_failed",
                     fix_suggestion="Check X or Y")
    raise
```

**Logging Pattern:**
```python
from app.core.logging import get_logger
logger = get_logger(__name__)

# Entry
logger.info("agent.lifecycle.initialized", model=model_name)

# Success
logger.info("agent.chat.response_completed", duration_ms=elapsed)

# Failure (in except block)
logger.exception("agent.chat.response_failed",
                 fix_suggestion="Verify GITHUB_API_KEY is set and valid")
```

**Config Pattern:**
```python
class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )
    new_field: str = "default_value"
```

**Router Pattern (from `health.py`):**
```python
router = APIRouter(tags=["chat"], prefix="/v1")

@router.post("/chat/completions")
async def chat_completions(request: ChatRequest) -> ChatResponse:
    ...
```

**Test Pattern (from `test_middleware.py`):**
```python
@pytest.fixture
def client(app: FastAPI) -> TestClient:
    return TestClient(app)

def test_endpoint_returns_expected(client: TestClient) -> None:
    response = client.post("/v1/chat/completions", json={...})
    assert response.status_code == 200
```

---

## IMPLEMENTATION PLAN

### Phase 1: Foundation — Dependencies & Config

Install `pydantic-ai[openai]`, update Settings with GitHub Models fields, update `.env.example`.

**Tasks:**
- Install `pydantic-ai[openai]` via `uv add`
- Add `github_api_key` and `github_models_model` to `Settings`
- Add new env vars to `.env.example`

### Phase 2: Core Agent — Singleton & Types

Create `app/core/agents/` package with typed agent singleton.

**Tasks:**
- Create `app/core/agents/types.py` — dependency dataclass, type aliases
- Create `app/core/agents/agent.py` — module-level agent singleton
- Create `app/core/agents/__init__.py` — re-exports

### Phase 3: Feature Slice — Chat Endpoint

Create `app/features/chat/` vertical slice with schemas and route.

**Tasks:**
- Create `app/features/chat/schemas.py` — request/response Pydantic models
- Create `app/features/chat/routes.py` — POST endpoint
- Create `app/features/chat/__init__.py`
- Create `app/features/__init__.py`
- Wire chat router into `app/main.py`

### Phase 4: Testing & Conftest

Set up root conftest and write tests for all new code.

**Tasks:**
- Create `conftest.py` at project root (next to `pyproject.toml`)
- Create `app/core/agents/tests/` with test_agent.py
- Create `app/features/chat/tests/` with test_routes.py

---

## STEP-BY-STEP TASKS

Execute every task in order. Each is atomic and independently testable.

### 1. ADD `pydantic-ai[openai]` dependency

- **IMPLEMENT**: Run `uv add "pydantic-ai[openai]"` — this pulls in the OpenAI SDK that `GitHubProvider` requires. Never edit `pyproject.toml` manually.
- **VALIDATE**: `uv run python -c "from pydantic_ai import Agent; from pydantic_ai.providers.github import GitHubProvider; print('OK')"`

### 2. UPDATE `app/core/config.py` — Add GitHub Models settings

- **IMPLEMENT**: Add two new fields to `Settings`:
  ```python
  # GitHub Models API (via Pydantic AI GitHubProvider)
  github_api_key: str = ""  # GitHub PAT with models:read scope; read by GitHubProvider from GITHUB_API_KEY env var
  github_models_model: str = "gpt-5-mini"  # Model from GitHub Models catalog
  ```
- **PATTERN**: Follow existing field style — type annotation, default value, inline comment
- **GOTCHA**: `github_api_key` has a default of `""` (empty string) — the agent creation will fail at runtime if not set, but we don't want to make it required at Settings level to avoid breaking the existing tests that don't need the agent. The `GitHubProvider` itself reads `GITHUB_API_KEY` from env directly, so this setting is for our own reference/logging. We could make it optional: `github_api_key: str = ""`.  
  **Alternative (preferred)**: Keep it `str = ""` so existing tests pass. The `GitHubProvider` reads `GITHUB_API_KEY` from env independently.
- **VALIDATE**: `uv run ruff check app/core/config.py && uv run mypy app/core/config.py`

### 3. UPDATE `.env.example` — Add GitHub Models section

- **IMPLEMENT**: Add a new section after the Database section:
  ```bash
  # =============================================================================
  # GitHub Models API (Pydantic AI GitHubProvider)
  # =============================================================================
  # GitHub personal access token with 'models:read' scope
  # Required for the AI agent to communicate with GitHub Models
  # Get one at: https://github.com/settings/tokens
  GITHUB_API_KEY=ghp_your_github_token_here

  # Model identifier from GitHub Models catalog
  # Available: gpt-4o, gpt-4o-mini, gpt-5, gpt-5-mini, gpt-5-nano, gpt-5-chat, o3-mini, o4-mini
  GITHUB_MODELS_MODEL=gpt-5-mini
  ```
- **PATTERN**: Match existing `.env.example` section style (header comment block, inline comments)
- **VALIDATE**: Visual inspection — no automated check needed

### 4. CREATE `app/core/agents/__init__.py`

- **IMPLEMENT**:
  ```python
  """Core agent package — Pydantic AI agent singleton and types."""
  ```
- **PATTERN**: `app/core/__init__.py` (one-line docstring)

### 5. CREATE `app/core/agents/types.py` — Agent dependency types

- **IMPLEMENT**: Define the agent dependencies dataclass and type aliases:
  ```python
  """Agent dependency types and type aliases.

  This module defines the typed dependency container for the Pydantic AI agent.
  Dependencies are injected via RunContext[AgentDependencies] in tool functions.
  """

  from dataclasses import dataclass


  @dataclass
  class AgentDependencies:
      """Typed dependency container for the Pydantic AI agent.

      All tool functions receive this via RunContext[AgentDependencies].
      Add fields here as features are added (e.g., vault_path, db_session).
      """

      # Placeholder — will be extended as features are added
      # Example future fields:
      # vault_path: Path
      # db_session: AsyncSession
  ```
- **PATTERN**: Mirror `app/shared/schemas.py` — module docstring, Google-style class docstring
- **IMPORTS**: `from dataclasses import dataclass`
- **GOTCHA**: Keep the dataclass minimal now — no fields yet. Fields get added when features need them (YAGNI). A dataclass with no fields is valid Python.
- **VALIDATE**: `uv run ruff check app/core/agents/types.py && uv run mypy app/core/agents/types.py`

### 6. CREATE `app/core/agents/agent.py` — Agent singleton

- **IMPLEMENT**: Module-level Pydantic AI agent with GitHubProvider:
  ```python
  """Pydantic AI agent singleton.

  This module creates the single agent instance used across the application.
  The agent is created at import time (module-level singleton) following
  Pydantic AI's recommendation: "Agents are designed for reuse, like FastAPI apps."

  Tools are registered via @vault_agent.tool decorators in feature modules,
  then imported as side effects in main.py.
  """

  from pydantic_ai import Agent
  from pydantic_ai.providers.github import GitHubProvider

  from app.core.agents.types import AgentDependencies
  from app.core.config import get_settings
  from app.core.logging import get_logger

  logger = get_logger(__name__)

  settings = get_settings()

  SYSTEM_INSTRUCTIONS = (
      "You are Paddy, an AI assistant for Obsidian vault management. "
      "You help users search, organize, and interact with their Obsidian notes "
      "using natural language. Be concise and helpful."
  )

  vault_agent: Agent[AgentDependencies, str] = Agent(
      settings.github_models_model,
      provider=GitHubProvider(),
      deps_type=AgentDependencies,
      instructions=SYSTEM_INSTRUCTIONS,
      retries=2,
  )

  logger.info(
      "agent.lifecycle.initialized",
      model=settings.github_models_model,
      provider="github",
  )
  ```
- **PATTERN**: Module-level singleton like `settings = get_settings()` in `main.py`. Logger at module level like `middleware.py`.
- **IMPORTS**: `pydantic_ai.Agent`, `pydantic_ai.providers.github.GitHubProvider`, local config/logging
- **GOTCHA**: 
  - Use `instructions` (not `system_prompt`) — recommended by Pydantic AI for chat apps where instructions should persist across conversation turns.
  - The Agent generic is `Agent[AgentDependencies, str]` — `AgentDependencies` is the deps type, `str` is the result type (plain text response).
  - `GitHubProvider()` reads `GITHUB_API_KEY` from env automatically — no need to pass api_key.
  - The log at module load time is intentional — fires once when first imported.
- **VALIDATE**: `uv run ruff check app/core/agents/agent.py && uv run mypy app/core/agents/agent.py`

### 7. UPDATE `app/core/agents/__init__.py` — Add re-exports  

- **IMPLEMENT**: Update to re-export key symbols:
  ```python
  """Core agent package — Pydantic AI agent singleton and types."""

  from app.core.agents.agent import vault_agent
  from app.core.agents.types import AgentDependencies

  __all__ = ["vault_agent", "AgentDependencies"]
  ```
- **VALIDATE**: `uv run ruff check app/core/agents/__init__.py && uv run mypy app/core/agents/__init__.py`

### 8. CREATE `app/features/__init__.py`

- **IMPLEMENT**:
  ```python
  """Feature slices package — vertical slice architecture."""
  ```

### 9. CREATE `app/features/chat/__init__.py`

- **IMPLEMENT**:
  ```python
  """Chat feature — simple chat endpoint for agent interaction."""
  ```

### 10. CREATE `app/features/chat/schemas.py` — Request/response schemas

- **IMPLEMENT**: Pydantic models for the chat endpoint:
  ```python
  """Chat feature schemas — request and response models."""

  from pydantic import BaseModel, Field


  class ChatMessage(BaseModel):
      """A single message in a chat conversation."""

      role: str = Field(description="Message role: 'user' or 'assistant'")
      content: str = Field(description="Message content text")


  class ChatRequest(BaseModel):
      """Request body for the chat endpoint."""

      message: str = Field(description="User message to send to the agent")


  class ChatResponse(BaseModel):
      """Response from the chat endpoint."""

      response: str = Field(description="Agent response text")
      model: str = Field(description="Model used for generation")
  ```
- **PATTERN**: Mirror `app/shared/schemas.py` — `BaseModel`, `Field` with descriptions
- **GOTCHA**: Keep it simple for now — no message history, no streaming. This is a test endpoint. The full OpenAI-compatible endpoint (`/v1/chat/completions`) with message history comes later as a separate feature.
- **VALIDATE**: `uv run ruff check app/features/chat/schemas.py && uv run mypy app/features/chat/schemas.py`

### 11. CREATE `app/features/chat/routes.py` — Chat endpoint

- **IMPLEMENT**: POST endpoint that runs the agent:
  ```python
  """Chat feature routes — simple chat endpoint for agent testing."""

  import time

  from fastapi import APIRouter

  from app.core.agents import AgentDependencies, vault_agent
  from app.core.config import get_settings
  from app.core.logging import get_logger
  from app.features.chat.schemas import ChatRequest, ChatResponse

  logger = get_logger(__name__)

  router = APIRouter(tags=["chat"], prefix="/v1")


  @router.post("/chat")
  async def chat(request: ChatRequest) -> ChatResponse:
      """Send a message to the agent and get a response.

      Simple test endpoint for verifying agent connectivity.
      Not the full OpenAI-compatible endpoint — that comes later.

      Args:
          request: Chat request with user message.

      Returns:
          Agent response with model info.
      """
      settings = get_settings()

      logger.info(
          "agent.chat.request_received",
          message_length=len(request.message),
          model=settings.github_models_model,
      )

      start_time = time.time()

      try:
          result = await vault_agent.run(
              request.message,
              deps=AgentDependencies(),
          )

          duration_ms = round((time.time() - start_time) * 1000, 2)

          logger.info(
              "agent.chat.response_completed",
              model=settings.github_models_model,
              duration_ms=duration_ms,
              response_length=len(result.output),
          )

          return ChatResponse(
              response=result.output,
              model=settings.github_models_model,
          )

      except Exception:
          duration_ms = round((time.time() - start_time) * 1000, 2)
          logger.exception(
              "agent.chat.response_failed",
              model=settings.github_models_model,
              duration_ms=duration_ms,
              fix_suggestion="Verify GITHUB_API_KEY is set and valid, and model name is correct",
          )
          raise
  ```
- **PATTERN**: Mirror `app/core/health.py` — `APIRouter`, Google-style docstring, `get_settings()` inside handler
- **IMPORTS**: Agent from `app.core.agents`, schemas from local feature
- **GOTCHA**:
  - Use `result.output` not `result.data` — Pydantic AI uses `.output` for the typed result (previously `.data` in older versions).
  - `logger.exception()` in the except block captures full traceback automatically.
  - Keep `deps=AgentDependencies()` — empty dataclass for now, will have fields later.
- **VALIDATE**: `uv run ruff check app/features/chat/routes.py && uv run mypy app/features/chat/routes.py`

### 12. UPDATE `app/main.py` — Register chat router

- **IMPLEMENT**: Add the chat router import and registration:
  ```python
  # After existing imports, add:
  from app.features.chat.routes import router as chat_router

  # After existing app.include_router(health_router), add:
  app.include_router(chat_router)
  ```
- **PATTERN**: Mirror existing `health_router` registration
- **GOTCHA**: Place the import near other router imports. Place `include_router` near existing ones.
- **VALIDATE**: `uv run ruff check app/main.py && uv run mypy app/main.py`

### 13. CREATE `conftest.py` — Root-level pytest configuration

- **IMPLEMENT**: Create at project root (next to `pyproject.toml`):
  ```python
  """Root-level pytest configuration.

  This conftest provides project-wide fixtures and configuration.
  It is discovered automatically by pytest since it sits next to pyproject.toml.
  """

  import os

  import pytest


  @pytest.fixture(autouse=True)
  def _set_test_env(monkeypatch: pytest.MonkeyPatch) -> None:
      """Set required environment variables for all tests.

      Ensures tests don't depend on a real .env file.
      Uses monkeypatch so env vars are automatically restored after each test.
      """
      monkeypatch.setenv("DATABASE_URL", "postgresql+asyncpg://test:test@localhost:5432/testdb")
      monkeypatch.setenv("ENVIRONMENT", "testing")
      monkeypatch.setenv("LOG_LEVEL", "DEBUG")

      # Clear the settings cache so each test gets fresh settings
      from app.core.config import get_settings

      get_settings.cache_clear()
  ```
- **PATTERN**: Follows `docs/pytest-standard.md` — `asyncio_mode = "auto"` is already set in `pyproject.toml`
- **GOTCHA**: 
  - The `autouse=True` fixture ensures all tests get required env vars without needing to manually set them.
  - `get_settings.cache_clear()` is critical — prevents cached settings from one test leaking into another.
  - Using `monkeypatch` (not `os.environ`) ensures env vars are restored after each test.
  - Some existing tests use `patch.dict(os.environ, {...})` — those still work on top of this fixture.
  - The leading underscore `_set_test_env` signals it's autouse/not called explicitly.
- **VALIDATE**: `uv run pytest --co -q` (collect tests to verify conftest is picked up)

### 14. CREATE `app/core/agents/tests/__init__.py`

- **IMPLEMENT**:
  ```python
  """Tests for core agent module."""
  ```

### 15. CREATE `app/core/agents/tests/test_agent.py` — Agent unit tests

- **IMPLEMENT**: Test agent creation, configuration, types:
  ```python
  """Tests for app.core.agents module."""

  import os
  from unittest.mock import patch

  from app.core.agents.types import AgentDependencies


  def test_agent_dependencies_is_dataclass():
      """Test AgentDependencies can be instantiated."""
      deps = AgentDependencies()
      assert deps is not None


  def test_agent_singleton_is_created():
      """Test vault_agent is created as module-level singleton."""
      from app.core.agents.agent import vault_agent

      assert vault_agent is not None


  def test_agent_has_instructions():
      """Test vault_agent has system instructions set."""
      from app.core.agents.agent import SYSTEM_INSTRUCTIONS

      assert "Paddy" in SYSTEM_INSTRUCTIONS
      assert "Obsidian" in SYSTEM_INSTRUCTIONS


  def test_agent_model_is_configurable():
      """Test agent uses model from settings."""
      with patch.dict(os.environ, {"GITHUB_MODELS_MODEL": "gpt-4o"}):
          # Agent is already created at module level with the original settings
          # This test verifies the settings field exists and is readable
          from app.core.config import Settings

          settings = Settings()  # type: ignore[call-arg]
          assert settings.github_models_model == "gpt-4o"


  def test_agent_dependencies_type():
      """Test agent has correct dependency type."""
      from app.core.agents.agent import vault_agent

      assert vault_agent.deps_type is AgentDependencies
  ```
- **PATTERN**: Mirror `app/core/tests/test_config.py` — `patch.dict(os.environ, {...})`, isolated assertions
- **GOTCHA**: 
  - Don't test actual LLM calls — those are integration tests.
  - Agent is module-level singleton, so we test its configuration, not re-creation.
  - Import `vault_agent` inside test functions to avoid import-time side effects at test collection.
- **VALIDATE**: `uv run ruff check app/core/agents/tests/test_agent.py && uv run pytest app/core/agents/tests/test_agent.py -v`

### 16. CREATE `app/features/chat/tests/__init__.py`

- **IMPLEMENT**:
  ```python
  """Tests for chat feature."""
  ```

### 17. CREATE `app/features/chat/tests/test_routes.py` — Chat endpoint tests

- **IMPLEMENT**: Test the chat endpoint with mocked agent:
  ```python
  """Tests for app.features.chat.routes module."""

  from unittest.mock import AsyncMock, MagicMock, patch

  import pytest
  from fastapi.testclient import TestClient

  from app.main import app


  @pytest.fixture
  def client() -> TestClient:
      """Create a test client for the FastAPI application."""
      return TestClient(app)


  def test_chat_endpoint_exists(client: TestClient):
      """Test /v1/chat endpoint exists and accepts POST."""
      with patch("app.features.chat.routes.vault_agent") as mock_agent:
          mock_result = MagicMock()
          mock_result.output = "Hello! I'm Paddy."
          mock_agent.run = AsyncMock(return_value=mock_result)

          response = client.post(
              "/v1/chat",
              json={"message": "Hello"},
          )

          assert response.status_code == 200


  def test_chat_endpoint_returns_response(client: TestClient):
      """Test chat endpoint returns agent response."""
      with patch("app.features.chat.routes.vault_agent") as mock_agent:
          mock_result = MagicMock()
          mock_result.output = "I can help with your Obsidian vault."
          mock_agent.run = AsyncMock(return_value=mock_result)

          response = client.post(
              "/v1/chat",
              json={"message": "What can you do?"},
          )

          data = response.json()
          assert data["response"] == "I can help with your Obsidian vault."
          assert "model" in data


  def test_chat_endpoint_returns_model_name(client: TestClient):
      """Test chat endpoint includes model name in response."""
      with patch("app.features.chat.routes.vault_agent") as mock_agent:
          mock_result = MagicMock()
          mock_result.output = "Test response"
          mock_agent.run = AsyncMock(return_value=mock_result)

          response = client.post(
              "/v1/chat",
              json={"message": "test"},
          )

          data = response.json()
          assert isinstance(data["model"], str)
          assert len(data["model"]) > 0


  def test_chat_endpoint_validates_request(client: TestClient):
      """Test chat endpoint rejects invalid request body."""
      response = client.post(
          "/v1/chat",
          json={},
      )

      assert response.status_code == 422


  def test_chat_endpoint_handles_agent_error(client: TestClient):
      """Test chat endpoint handles agent errors gracefully."""
      with patch("app.features.chat.routes.vault_agent") as mock_agent:
          mock_agent.run = AsyncMock(side_effect=RuntimeError("LLM connection failed"))

          response = client.post(
              "/v1/chat",
              json={"message": "Hello"},
          )

          assert response.status_code == 500


  def test_chat_endpoint_logs_request(client: TestClient):
      """Test chat endpoint logs request received event."""
      with (
          patch("app.features.chat.routes.vault_agent") as mock_agent,
          patch("app.features.chat.routes.logger") as mock_logger,
      ):
          mock_result = MagicMock()
          mock_result.output = "Response"
          mock_agent.run = AsyncMock(return_value=mock_result)

          client.post("/v1/chat", json={"message": "Hello"})

          mock_logger.info.assert_any_call(
              "agent.chat.request_received",
              message_length=5,
              model=mock_logger.info.call_args_list[0][1].get("model", "gpt-5-mini"),
          )
  ```
- **PATTERN**: Mirror `app/core/tests/test_middleware.py` — `TestClient`, `patch`, `MagicMock`/`AsyncMock`
- **GOTCHA**: 
  - Must mock `vault_agent` in the routes module (`app.features.chat.routes.vault_agent`), not at `app.core.agents`.
  - Use `AsyncMock` for `vault_agent.run` since it's an async method.
  - Mock `result.output` (not `result.data`).
  - The test for 500 error status depends on FastAPI's default exception handling.
- **VALIDATE**: `uv run ruff check app/features/chat/tests/test_routes.py && uv run pytest app/features/chat/tests/test_routes.py -v`

---

## TESTING STRATEGY

### Unit Tests
- `app/core/agents/tests/test_agent.py` — Agent singleton creation, config, types
- `app/features/chat/tests/test_routes.py` — Endpoint behavior with mocked agent

All unit tests mock the LLM. No real API calls in unit tests.

### Integration Tests
- Not in scope for this plan. Future integration test will verify actual GitHub Models API connectivity.

### Edge Cases
- Empty message string → Should still work (agent handles it)
- Missing `GITHUB_API_KEY` env var → `GitHubProvider` raises `UserError` at import time
- Invalid model name → Agent creation succeeds but first `run()` call fails
- Request body missing required field → 422 validation error from FastAPI

---

## VALIDATION COMMANDS

### Level 1: Syntax & Style

**Ruff linting:**
```bash
uv run ruff check .
```
Expected: No errors

**Ruff formatting:**
```bash
uv run ruff format . --check
```
Expected: All files formatted correctly

**Fix issues automatically:**
```bash
uv run ruff check . --fix && uv run ruff format .
```

### Level 2: Type Checking

**MyPy strict mode:**
```bash
uv run mypy app/
```
Expected: Success: no issues found

**Pyright strict mode:**
```bash
uv run pyright app/
```
Expected: 0 errors

### Level 3: Unit Tests

**Run all tests:**
```bash
uv run pytest -v
```
Expected: All tests pass, 0 failures

**Run agent tests only:**
```bash
uv run pytest app/core/agents/tests/ -v
```
Expected: 5 tests pass

**Run endpoint tests only:**
```bash
uv run pytest app/features/chat/tests/ -v
```
Expected: 6 tests pass

### Level 4: Manual Validation

**Start server:**
```bash
uv run uvicorn app.main:app --reload --port 8030
```

**Test health endpoint:**
```bash
curl http://localhost:8030/health
```
Expected: `{"status":"healthy","service":"api"}`

**Test agent endpoint** (requires valid GITHUB_API_KEY in .env):
```bash
curl -X POST http://localhost:8030/v1/chat \
    -H "Content-Type: application/json" \
    -d '{"message": "Hello, who are you?"}'
```

### Level 5: Additional Validation

**Import validation:**
```bash
uv run python -c "from app.core.agents import vault_agent, AgentDependencies; print('✓ Agent imports work')"
uv run python -c "from app.features.chat.routes import router; print('✓ Route imports work')"
uv run python -c "from app.features.chat.schemas import ChatRequest, ChatResponse; print('✓ Schema imports work')"
```

**Configuration validation:**
```bash
uv run python -c "from app.core.config import get_settings; s = get_settings(); print(f'✓ Model: {s.github_models_model}')"
```

---

## ACCEPTANCE CRITERIA

- [ ] `pydantic-ai[openai]` dependency installed via `uv add`
- [ ] `GITHUB_API_KEY` and `GITHUB_MODELS_MODEL` in Settings and `.env.example`
- [ ] Agent singleton created in `app/core/agents/agent.py` with `gpt-5-mini` default
- [ ] `AgentDependencies` dataclass defined in `app/core/agents/types.py`
- [ ] `POST /v1/chat` endpoint returns agent response with model name
- [ ] Root `conftest.py` provides test env vars for all tests
- [ ] All existing tests still pass (no regressions)
- [ ] All new tests pass
- [ ] `uv run ruff check .` — zero errors
- [ ] `uv run ruff format . --check` — all files formatted correctly
- [ ] `uv run mypy app/` — zero errors
- [ ] Structured logging follows `agent.{component}.{action}_{state}` naming

---

## COMPLETION CHECKLIST

- [ ] All tasks completed in order (1–17)
- [ ] Each task validation passed immediately
- [ ] All validation commands executed successfully
- [ ] Full test suite passes (unit + existing tests, no integration)
- [ ] No linting or type checking errors
- [ ] Acceptance criteria all met

---

## NOTES

### Model Selection
`gpt-5-3` does not exist on GitHub Models. The available GPT-5 family models are:
- `gpt-5` — Full GPT-5, logic-heavy and multi-step tasks
- `gpt-5-mini` — Lightweight version for cost-sensitive applications ← **SELECTED as default**
- `gpt-5-nano` — Optimized for speed, low latency
- `gpt-5-chat` (preview) — Natural, multimodal conversations

`gpt-5-mini` was chosen as the default because it's the best balance of capability and cost for development/testing. The model is configurable via `GITHUB_MODELS_MODEL` env var.

### python-dotenv
Already installed (`python-dotenv>=1.2.1` in `pyproject.toml`). The `pydantic-settings` `SettingsConfigDict` already has `env_file=".env"` configured — it handles `.env` loading automatically. No additional setup needed.

### Design Decisions
1. **`core/agents/` not `core/agent.py`** — Package structure allows `types.py` alongside `agent.py` for clean separation, plus a `tests/` subdirectory.
2. **`str = ""` for `github_api_key` in Settings** — Avoids breaking existing tests that don't set this var. `GitHubProvider` reads `GITHUB_API_KEY` from env independently.
3. **Simple `/v1/chat` endpoint, not full OpenAI-compatible** — The full `/v1/chat/completions` with message history, streaming, and OpenAI format is a separate feature. This endpoint is for quick agent connectivity testing.
4. **Root `conftest.py` with `autouse` fixture** — Ensures all tests get required env vars without manual setup. Uses `monkeypatch` for proper cleanup. Clears settings cache to prevent cross-test contamination.
5. **Module-level agent singleton** — Created at import time per Pydantic AI docs: "Agents are designed for reuse, like FastAPI apps." No lifespan dependency needed.
6. **`instructions` not `system_prompt`** — Pydantic AI recommends `instructions` for chat use cases. Instructions are included in every request and persist across conversation turns.

### Risk: Import-Time Side Effects
The agent singleton is created when `app.core.agents.agent` is first imported. This triggers `GitHubProvider()` which reads `GITHUB_API_KEY`. In tests, the root conftest sets env vars before any imports happen (pytest loads conftest first). If `GITHUB_API_KEY` is not set in tests, the GitHubProvider may raise — tests that import the agent module should mock it or ensure the env var is set.

The recommended approach: In test files that import the agent, mock `vault_agent` rather than importing it directly. This avoids the provider initialization issue entirely.
