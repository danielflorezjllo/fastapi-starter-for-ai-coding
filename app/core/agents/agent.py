"""Module-level Pydantic AI agent singleton.

Creates a single agent instance configured with GitHub Models API
via GitHubProvider. Tools register against this instance using
``@vault_agent.tool`` decorators in feature modules.
"""

from pydantic_ai import Agent
from pydantic_ai.models.openai import OpenAIChatModel
from pydantic_ai.providers.github import GitHubProvider

from app.core.agents.types import AgentDeps
from app.core.config import get_settings
from app.core.logging import get_logger

logger = get_logger(__name__)

settings = get_settings()

_provider = GitHubProvider(api_key=settings.github_api_key)
_model = OpenAIChatModel(settings.github_models_model, provider=_provider)

vault_agent: Agent[AgentDeps, str] = Agent(
    _model,
    deps_type=AgentDeps,
    system_prompt=(
        "You are a helpful AI assistant for the Obsidian vault. "
        "Answer questions clearly and concisely."
    ),
    name="vault_agent",
)

logger.info(
    "agent.lifecycle.initialized",
    model=settings.github_models_model,
    agent_name="vault_agent",
)
