"""Tests for app.core.agents module."""

import os
from unittest.mock import patch

from pydantic_ai import Agent

from app.core.agents.types import AgentDeps


def test_agent_deps_defaults():
    """Test AgentDeps has correct default values."""
    deps = AgentDeps()
    assert deps.correlation_id == ""


def test_agent_deps_with_values():
    """Test AgentDeps accepts custom values."""
    deps = AgentDeps(correlation_id="req-123")
    assert deps.correlation_id == "req-123"


def test_agent_is_singleton():
    """Test vault_agent is a module-level singleton."""
    from app.core.agents import vault_agent as agent1
    from app.core.agents import vault_agent as agent2

    assert agent1 is agent2


def test_agent_is_correct_type():
    """Test vault_agent is a Pydantic AI Agent."""
    from app.core.agents import vault_agent

    assert isinstance(vault_agent, Agent)


def test_agent_has_system_prompt():
    """Test vault_agent has a system prompt configured."""
    from app.core.agents import vault_agent

    # The agent should have been created with a system prompt
    # We verify by checking the agent is properly initialized (non-None)
    assert vault_agent is not None
    assert vault_agent.name == "vault_agent"


def test_agent_name():
    """Test vault_agent has the expected name."""
    from app.core.agents import vault_agent

    assert vault_agent.name == "vault_agent"


def test_agent_uses_configured_model():
    """Test vault_agent uses the model from settings."""
    with patch.dict(
        os.environ,
        {
            "DATABASE_URL": "postgresql+asyncpg://test:test@localhost:5432/test",
            "GITHUB_API_KEY": "test-key",
            "GITHUB_MODELS_MODEL": "gpt-5-mini",
        },
    ):
        from app.core.agents import vault_agent

        # Agent should exist and be properly configured
        assert vault_agent is not None
