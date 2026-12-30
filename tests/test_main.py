from collections.abc import AsyncIterator

import pytest

from mini_fastapi_capstone.core.config import get_settings
from mini_fastapi_capstone.lifespan import db, lifespan
from mini_fastapi_capstone.main import create_user
from mini_fastapi_capstone.router import dispatch
from mini_fastapi_capstone.services.schemas import Role


@pytest.fixture
async def app_context(monkeypatch: pytest.MonkeyPatch) -> AsyncIterator[None]:
    monkeypatch.setenv("APP_NAME", "Mini-FastAPI-Test")
    get_settings.cache_clear()
    async with lifespan():
        assert db["connected"] is True
        yield
    assert db["connected"] is False
    get_settings.cache_clear()


@pytest.mark.usefixtures("app_context")
async def test_create_user_success() -> None:
    assert create_user.__name__ == "create_user"
    resq = await dispatch(
        "POST",
        "/users",
        {
            "username": "Alice",
            "email": "alice@example.com",
            "password": "secret123",
            "role": Role.ADMIN,
        },
    )
    assert resq["code"] == 200
    data = resq["data"]
    assert data["id"] == 1
    assert data["username"] == "Alice"
    assert data["email"] == "alice@example.com"
    assert data["role"] == "admin"
    assert data["app_name"] == "Mini-FastAPI-Test"
    assert "password" not in data


@pytest.mark.usefixtures("app_context")
async def test_create_invalid_password_returns_422() -> None:
    resq = await dispatch(
        "POST",
        "/users",
        {
            "username": "Bob",
            "email": "bob@example.com",
            "password": "abc",
        },
    )
    assert resq["code"] == 422
    assert resq["errors"][0]["loc"] == ("password",)


@pytest.mark.usefixtures("app_context")
async def test_unknown_route_returns_404() -> None:
    resp = await dispatch("GET", "/does-not-exist")
    assert resp["code"] == 404
    assert "not found" in resp["detail"].lower()
