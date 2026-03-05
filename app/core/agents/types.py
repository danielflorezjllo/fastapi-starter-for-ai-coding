"""Typed dependencies and type aliases for the Pydantic AI agent."""

from dataclasses import dataclass


@dataclass
class AgentDeps:
    """Dependency container injected into every agent run.

    Provides typed access to shared resources that tools and the agent
    need during execution. Extended by feature slices as needed.

    Attributes:
        correlation_id: Request correlation ID for log tracing.
    """

    correlation_id: str = ""
