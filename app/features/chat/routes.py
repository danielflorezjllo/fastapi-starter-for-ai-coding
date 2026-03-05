"""Chat endpoint — sends messages to the Pydantic AI agent and returns responses."""

import time

from fastapi import APIRouter

from app.core.agents import AgentDeps, vault_agent
from app.core.config import get_settings
from app.core.logging import get_logger, get_request_id
from app.features.chat.schemas import ChatRequest, ChatResponse

logger = get_logger(__name__)

router = APIRouter(tags=["chat"], prefix="/v1")


@router.post("/chat/completions")
async def chat_completions(request: ChatRequest) -> ChatResponse:
    """Send a message to the AI agent and return its response.

    Extracts the last user message from the conversation, runs the agent,
    and returns the response text with model metadata.

    Args:
        request: Chat request with conversation messages.

    Returns:
        ChatResponse with the agent's reply and model info.
    """
    settings = get_settings()
    correlation_id = get_request_id()

    # Extract the last user message
    user_messages = [m for m in request.messages if m.role == "user"]
    user_prompt = user_messages[-1].content if user_messages else ""

    logger.info(
        "agent.chat.request_received",
        correlation_id=correlation_id,
        message_count=len(request.messages),
        model=request.model or settings.github_models_model,
    )

    start_time = time.time()

    try:
        result = await vault_agent.run(
            user_prompt,
            deps=AgentDeps(correlation_id=correlation_id),
        )
        duration_ms = (time.time() - start_time) * 1000

        logger.info(
            "agent.chat.response_completed",
            correlation_id=correlation_id,
            duration_ms=round(duration_ms, 1),
            model=settings.github_models_model,
        )

        return ChatResponse(
            response=result.output,
            model=settings.github_models_model,
        )
    except Exception:
        duration_ms = (time.time() - start_time) * 1000
        logger.exception(
            "agent.chat.response_failed",
            correlation_id=correlation_id,
            duration_ms=round(duration_ms, 1),
            fix_suggestion="Verify GITHUB_API_KEY is set and valid, "
            "and the model name is available on GitHub Models",
        )
        raise
