"""Tests for app.features.chat.routes module."""

from unittest.mock import AsyncMock, patch

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.features.chat.routes import router
from app.features.chat.schemas import ChatMessage, ChatRequest, ChatResponse


@pytest.fixture
def app() -> FastAPI:
    """Create a test FastAPI application with the chat router."""
    test_app = FastAPI()
    test_app.include_router(router)
    return test_app


@pytest.fixture
def client(app: FastAPI) -> TestClient:
    """Create a test client."""
    return TestClient(app)


def test_chat_request_schema():
    """Test ChatRequest schema validation."""
    request = ChatRequest(
        messages=[ChatMessage(role="user", content="Hello")],
    )
    assert len(request.messages) == 1
    assert request.messages[0].role == "user"
    assert request.messages[0].content == "Hello"
    assert request.model is None


def test_chat_request_with_model():
    """Test ChatRequest schema with optional model."""
    request = ChatRequest(
        messages=[ChatMessage(role="user", content="Hello")],
        model="gpt-5",
    )
    assert request.model == "gpt-5"


def test_chat_response_schema():
    """Test ChatResponse schema."""
    response = ChatResponse(response="Hi there!", model="gpt-5-mini")
    assert response.response == "Hi there!"
    assert response.model == "gpt-5-mini"


def test_chat_completions_endpoint(client: TestClient) -> None:
    """Test POST /v1/chat/completions returns a valid response."""
    mock_result = AsyncMock()
    mock_result.output = "Hello! How can I help you?"

    with patch("app.features.chat.routes.vault_agent") as mock_agent:
        mock_agent.run = AsyncMock(return_value=mock_result)

        response = client.post(
            "/v1/chat/completions",
            json={
                "messages": [{"role": "user", "content": "Hello"}],
            },
        )

    assert response.status_code == 200
    data = response.json()
    assert "response" in data
    assert data["response"] == "Hello! How can I help you?"
    assert "model" in data


def test_chat_completions_uses_last_user_message(client: TestClient) -> None:
    """Test endpoint extracts the last user message."""
    mock_result = AsyncMock()
    mock_result.output = "Response to second"

    with patch("app.features.chat.routes.vault_agent") as mock_agent:
        mock_agent.run = AsyncMock(return_value=mock_result)

        response = client.post(
            "/v1/chat/completions",
            json={
                "messages": [
                    {"role": "user", "content": "First message"},
                    {"role": "assistant", "content": "First response"},
                    {"role": "user", "content": "Second message"},
                ],
            },
        )

    assert response.status_code == 200
    # Verify the agent was called with the last user message
    mock_agent.run.assert_called_once()
    call_args = mock_agent.run.call_args
    assert call_args[0][0] == "Second message"


def test_chat_completions_agent_error(client: TestClient) -> None:
    """Test endpoint propagates agent errors."""
    with patch("app.features.chat.routes.vault_agent") as mock_agent:
        mock_agent.run = AsyncMock(side_effect=RuntimeError("LLM API failed"))

        with pytest.raises(RuntimeError, match="LLM API failed"):
            client.post(
                "/v1/chat/completions",
                json={
                    "messages": [{"role": "user", "content": "Hello"}],
                },
            )


def test_chat_completions_empty_messages(client: TestClient) -> None:
    """Test endpoint handles empty user messages gracefully."""
    mock_result = AsyncMock()
    mock_result.output = "I didn't receive a message."

    with patch("app.features.chat.routes.vault_agent") as mock_agent:
        mock_agent.run = AsyncMock(return_value=mock_result)

        response = client.post(
            "/v1/chat/completions",
            json={
                "messages": [{"role": "system", "content": "You are helpful"}],
            },
        )

    assert response.status_code == 200
    # Agent should be called with empty string when no user messages
    call_args = mock_agent.run.call_args
    assert call_args[0][0] == ""
