import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from pydantic import ValidationError

from app.config import Settings, settings
from app.core.exceptions import register_handlers
from app.core.security import configure_cors
from app.main import app


@pytest.fixture
def client():
    with TestClient(app) as client:
        yield client


def test_root(client):
    response = client.get("/")
    assert response.status_code == 200
    assert response.json() == {
        "message": f"Welcome to {settings.app_name} API",
        "version": settings.app_version,
    }


def test_health(client):
    response = client.get(f"{settings.api_prefix}/health")
    assert response.status_code == 200
    assert response.json() == {
        "status": "healthy",
        "application": settings.app_name,
        "version": settings.app_version,
    }


def test_not_found(client):
    response = client.get("/missing")
    assert response.status_code == 404
    assert response.json() == {"code": "http_error", "message": "Not Found"}


def test_unexpected_error_is_safe():
    isolated = FastAPI()
    register_handlers(isolated)

    @isolated.get("/")
    async def broken():
        raise RuntimeError("sensitive information")

    with TestClient(isolated) as client:
        response = client.get("/")
    assert response.status_code == 500
    assert response.json() == {
        "code": "internal_error",
        "message": "Internal server error.",
    }


@pytest.mark.parametrize(
    "overrides",
    [{"max_upload_size_bytes": 0}, {"cors_origins": ["*"]}, {"api_prefix": "v1"}],
)
def test_invalid_settings(overrides):
    with pytest.raises(ValidationError):
        Settings(_env_file=None, **overrides)


def test_cors_only_allows_configured_origin():
    isolated = FastAPI()
    configure_cors(isolated, ["https://allowed.example"])
    with TestClient(isolated) as client:
        for origin, expected in [
            ("https://allowed.example", 200),
            ("https://other.example", 400),
        ]:
            response = client.options(
                "/", headers={"Origin": origin, "Access-Control-Request-Method": "GET"}
            )
            assert response.status_code == expected
            assert response.headers.get("access-control-allow-origin") == (
                origin if expected == 200 else None
            )
