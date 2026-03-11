import pytest
from httpx import ASGITransport, AsyncClient
from unittest.mock import AsyncMock, MagicMock, patch

from app.main import app


@pytest.mark.asyncio
async def test_missing_api_key_when_auth_required(monkeypatch):
    """Returns 401 when APP_API_KEY is set but no key is provided."""
    monkeypatch.setattr("app.auth.settings.app_api_key", "secret")
    monkeypatch.setattr("app.auth.settings.auth_disabled", False)

    mock_result = MagicMock()
    mock_result.output = "hello"

    with patch("app.routers.chat.agent") as mock_agent:
        mock_agent.run = AsyncMock(return_value=mock_result)
        async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as c:
            response = await c.post("/chat", json={"message": "hi"})

    assert response.status_code == 401


@pytest.mark.asyncio
async def test_valid_api_key_accepted(monkeypatch, db_session):
    """Returns 200 when correct API key is provided."""
    from app.database import get_db

    monkeypatch.setattr("app.auth.settings.app_api_key", "secret")
    monkeypatch.setattr("app.auth.settings.auth_disabled", False)

    mock_result = MagicMock()
    mock_result.output = "hello"

    async def override_get_db():
        yield db_session

    app.dependency_overrides[get_db] = override_get_db

    with patch("app.routers.chat.agent") as mock_agent:
        mock_agent.run = AsyncMock(return_value=mock_result)
        async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as c:
            response = await c.post(
                "/chat",
                json={"message": "hi"},
                headers={"X-API-Key": "secret"},
            )

    app.dependency_overrides.clear()
    assert response.status_code == 200


@pytest.mark.asyncio
async def test_no_api_key_and_auth_not_disabled(monkeypatch):
    """Returns 500 when APP_API_KEY is unset and AUTH_DISABLED is not set."""
    monkeypatch.setattr("app.auth.settings.app_api_key", None)
    monkeypatch.setattr("app.auth.settings.auth_disabled", False)

    mock_result = MagicMock()
    mock_result.output = "hello"

    with patch("app.routers.chat.agent") as mock_agent:
        mock_agent.run = AsyncMock(return_value=mock_result)
        async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as c:
            response = await c.post("/chat", json={"message": "hi"})

    assert response.status_code == 500
