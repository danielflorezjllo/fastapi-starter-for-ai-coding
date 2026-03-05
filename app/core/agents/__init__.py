"""Core agent package — Pydantic AI agent singleton and typed dependencies."""

from app.core.agents.agent import vault_agent
from app.core.agents.types import AgentDeps

__all__ = ["AgentDeps", "vault_agent"]
