"""Tests for the application shell; no real model calls are allowed here."""

import os

os.environ.setdefault("LLM_PROVIDER", "fake")
os.environ.setdefault("APP_ENV", "test")

from fastapi.testclient import TestClient

from backend.app.core.config import Settings
from backend.app.llm.gateway import LLMGateway
from backend.app.main import create_app


def make_client() -> TestClient:
    settings = Settings(
        app_env="test",
        llm_provider="fake",
        cors_origins=["http://localhost:5173"],
        log_file="logs/test.log",
    )
    return TestClient(create_app(settings))


def test_health_response_has_request_id():
    with make_client() as client:
        response = client.get("/api/v1/health", headers={"X-Request-ID": "req_test"})
    assert response.status_code == 200
    payload = response.json()
    assert payload["success"] is True
    assert payload["request_id"] == "req_test"
    assert response.headers["X-Request-ID"] == "req_test"


def test_validation_errors_use_standard_shape():
    with make_client() as client:
        response = client.post("/api/v1/outlines", json={})
    assert response.status_code == 422
    payload = response.json()
    assert payload["success"] is False
    assert payload["error"]["code"] == "VALIDATION_ERROR"


def test_legacy_health_route_remains_available():
    with make_client() as client:
        response = client.get("/api/health")
    assert response.status_code == 200


def test_new_and_legacy_qa_create_routes_are_available():
    with make_client() as client:
        new_response = client.post("/api/v1/qa/conversations")
        legacy_response = client.post("/api/qa/create")
    assert new_response.status_code == 200
    assert legacy_response.status_code == 200
    assert new_response.json()["data"]["conversation_id"]


def test_application_catalog_contains_frontend_cards():
    with make_client() as client:
        new_response = client.get("/api/v1/apps")
        legacy_response = client.post("/api/apps")
    assert new_response.status_code == 200
    assert legacy_response.status_code == 200
    assert len(new_response.json()["data"]) == 10
    urls = {item["redirect_url"] for item in new_response.json()["data"]}
    assert "/modules/classroom" in urls
    assert "/modules/mistake-book" in urls


def test_not_found_uses_business_safe_error():
    with make_client() as client:
        response = client.post(
            "/api/v1/qa/conversations/detail",
            json={"conversation_id": "missing"},
        )
    assert response.status_code == 404
    assert response.json()["error"]["code"] == "RESOURCE_NOT_FOUND"


def test_fake_gateway_is_explicitly_simulated():
    gateway = LLMGateway(Settings(app_env="test", llm_provider="fake"))
    model = gateway.get_chat_model()
    assert model.is_simulated is True
    assert model.invoke("hello").content


def test_production_rejects_wildcard_cors():
    settings = Settings(
        app_env="production",
        llm_provider="fake",
        cors_origins=["*"],
        log_file="logs/test.log",
    )
    try:
        create_app(settings)
    except RuntimeError as exc:
        assert "CORS" in str(exc)
    else:
        raise AssertionError("production wildcard CORS must be rejected")
