import asyncio
from unittest.mock import AsyncMock

import httpx
import pytest

from app.services.github_client import GitHubClient


@pytest.fixture
def client(monkeypatch):
    monkeypatch.setenv("GITHUB_TOKEN", "mock_test_token")
    return GitHubClient()


def mock_response(monkeypatch, status, data=None, headers=None):

    response = httpx.Response(
        status_code=status,
        json=data or {},
        headers=headers or {},
        request=httpx.Request(
            "GET",
            "https://api.github.com/test"
        )
    )

    mocked_get = AsyncMock(return_value=response)

    monkeypatch.setattr(
        httpx.AsyncClient,
        "get",
        mocked_get
    )

    return mocked_get


def test_client_initialization(client):
    assert client.token == "mock_test_token"


def test_authorization_header(client):
    assert client.headers["Authorization"] == "Bearer mock_test_token"


def test_accept_header(client):
    assert client.headers["Accept"] == "application/vnd.github+json"


def test_missing_token(monkeypatch):
    monkeypatch.delenv("GITHUB_TOKEN", raising=False)

    with pytest.raises(ValueError):
        GitHubClient()


def test_successful_request(client, monkeypatch):
    mock_response(monkeypatch, 200, {"name": "DevPilot"})

    response = asyncio.run(client.get("/test"))

    assert response.status_code == 200
    assert response.json()["name"] == "DevPilot"


def test_invalid_endpoint(client):
    with pytest.raises(ValueError):
        asyncio.run(client.get("invalid-endpoint"))


def test_double_slash_endpoint(client):
    with pytest.raises(ValueError):
        asyncio.run(client.get("//example.com"))


def test_unauthorized(client, monkeypatch):
    mock_response(monkeypatch, 401)

    with pytest.raises(ValueError, match="Invalid or expired"):
        asyncio.run(client.get("/test"))


def test_forbidden(client, monkeypatch):
    mock_response(monkeypatch, 403)

    with pytest.raises(RuntimeError, match="access denied"):
        asyncio.run(client.get("/test"))


def test_rate_limit_exceeded(client, monkeypatch):
    mock_response(
        monkeypatch,
        403,
        headers={"X-RateLimit-Remaining": "0"}
    )

    with pytest.raises(RuntimeError, match="rate limit exceeded"):
        asyncio.run(client.get("/test"))


def test_too_many_requests(client, monkeypatch):
    mock_response(monkeypatch, 429)

    with pytest.raises(RuntimeError):
        asyncio.run(client.get("/test"))


def test_resource_not_found(client, monkeypatch):
    mock_response(monkeypatch, 404)

    with pytest.raises(ValueError, match="not found"):
        asyncio.run(client.get("/test"))


def test_server_error(client, monkeypatch):
    mock_response(monkeypatch, 500)

    with pytest.raises(RuntimeError, match="request failed"):
        asyncio.run(client.get("/test"))


def test_timeout(client, monkeypatch):
    monkeypatch.setattr(
        httpx.AsyncClient,
        "get",
        AsyncMock(
            side_effect=httpx.TimeoutException("Timeout")
        )
    )

    with pytest.raises(RuntimeError, match="timed out"):
        asyncio.run(client.get("/test"))


def test_connection_error(client, monkeypatch):
    monkeypatch.setattr(
        httpx.AsyncClient,
        "get",
        AsyncMock(
            side_effect=httpx.ConnectError("Connection failed")
        )
    )

    with pytest.raises(RuntimeError, match="request failed"):
        asyncio.run(client.get("/test"))
