"""Request and response schemas for the chat endpoint."""

from pydantic import BaseModel, Field


class ChatMessage(BaseModel):
    """A single message in the chat conversation.

    Attributes:
        role: The role of the message author (user, assistant, system).
        content: The text content of the message.
    """

    role: str = Field(description="Message author role: user, assistant, or system")
    content: str = Field(description="Text content of the message")


class ChatRequest(BaseModel):
    """Request body for the chat completions endpoint.

    Attributes:
        messages: List of conversation messages.
        model: Optional model override (uses configured default if omitted).
    """

    messages: list[ChatMessage] = Field(description="Conversation messages in chronological order")
    model: str | None = Field(
        default=None, description="Model override (uses server default if omitted)"
    )


class ChatResponse(BaseModel):
    """Response body from the chat completions endpoint.

    Attributes:
        response: The assistant's reply text.
        model: The model that generated the response.
    """

    response: str = Field(description="Assistant reply text")
    model: str = Field(description="Model that generated the response")
