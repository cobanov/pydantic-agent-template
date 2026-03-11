import pytest
from httpx import AsyncClient
from unittest.mock import AsyncMock, MagicMock, patch
from sqlalchemy import select

from app.models import Conversation


@pytest.mark.asyncio
async def test_chat_returns_response(client: AsyncClient):
    mock_result = MagicMock()
    mock_result.output = "I am an AI assistant."

    with patch("app.routers.chat.agent") as mock_agent:
        mock_agent.run = AsyncMock(return_value=mock_result)
        response = await client.post("/chat", json={"message": "Hello"})

    assert response.status_code == 200
    data = response.json()
    assert data["response"] == "I am an AI assistant."
    assert data["conversation_id"] is not None


@pytest.mark.asyncio
async def test_chat_persists_to_db(client: AsyncClient, db_session):
    mock_result = MagicMock()
    mock_result.output = "Stored response."

    with patch("app.routers.chat.agent") as mock_agent:
        mock_agent.run = AsyncMock(return_value=mock_result)
        response = await client.post("/chat", json={"message": "Save this"})

    assert response.status_code == 200
    conversation_id = response.json()["conversation_id"]

    result = await db_session.execute(
        select(Conversation).where(Conversation.conversation_id == conversation_id)
    )
    row = result.scalar_one()
    assert row.message == "Save this"
    assert row.response == "Stored response."


@pytest.mark.asyncio
async def test_chat_continues_conversation(client: AsyncClient):
    mock_result = MagicMock()
    mock_result.output = "Turn 1 response."

    with patch("app.routers.chat.agent") as mock_agent:
        mock_agent.run = AsyncMock(return_value=mock_result)
        r1 = await client.post("/chat", json={"message": "First message"})

    assert r1.status_code == 200
    conversation_id = r1.json()["conversation_id"]

    mock_result2 = MagicMock()
    mock_result2.output = "Turn 2 response."

    with patch("app.routers.chat.agent") as mock_agent2:
        mock_agent2.run = AsyncMock(return_value=mock_result2)
        r2 = await client.post(
            "/chat",
            json={"message": "Second message", "conversation_id": conversation_id},
        )
        call_args = mock_agent2.run.call_args

    assert r2.status_code == 200
    assert r2.json()["conversation_id"] == conversation_id
    # Verify history was passed to the agent
    assert len(call_args.kwargs.get("message_history", [])) == 2


@pytest.mark.asyncio
async def test_chat_empty_message_rejected(client: AsyncClient):
    response = await client.post("/chat", json={"message": "   "})
    assert response.status_code == 422


@pytest.mark.asyncio
async def test_chat_message_too_long_rejected(client: AsyncClient):
    response = await client.post("/chat", json={"message": "x" * 10_001})
    assert response.status_code == 422


@pytest.mark.asyncio
async def test_chat_agent_failure_returns_502(client: AsyncClient):
    with patch("app.routers.chat.agent") as mock_agent:
        mock_agent.run = AsyncMock(side_effect=RuntimeError("OpenAI down"))
        response = await client.post("/chat", json={"message": "Hello"})

    assert response.status_code == 502
