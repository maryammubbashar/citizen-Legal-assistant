from uuid import uuid4

from app.api.deps import get_db_session
from app.services.conversations import ConversationService
from app.services.errors import ServiceError

AUTH_HEADERS = {"Authorization": "Bearer valid-test-token"}


def test_health_endpoint(client):
    response = client.get("/api/v1/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_database_health_endpoint_reports_unconfigured_database(client):
    response = client.get("/api/v1/health/db")
    assert response.status_code == 503
    assert response.json()["error"]["code"] == "database_unavailable"


def test_languages_endpoint(client):
    response = client.get("/api/v1/languages")
    assert response.status_code == 200
    assert {language["code"] for language in response.json()} == {
        "en",
        "ur",
        "ur-Latn",
        "pa",
    }


def test_categories_endpoint_reports_unconfigured_database(client):
    response = client.get("/api/v1/legal-categories")
    assert response.status_code == 503
    assert response.json()["error"]["code"] == "database_unavailable"


def test_conversations_endpoint_requires_authentication(client):
    response = client.get("/api/v1/conversations")
    assert response.status_code == 401
    assert response.json()["error"]["code"] == "unauthorized"


def test_create_conversation_endpoint_checks_database(client):
    response = client.post(
        "/api/v1/conversations",
        headers=AUTH_HEADERS,
        json={"language": "en"},
    )
    assert response.status_code == 503
    assert response.json()["error"]["code"] == "database_unavailable"


def test_conversation_messages_endpoint_checks_database(client):
    response = client.get(
        f"/api/v1/conversations/{uuid4()}/messages",
        headers=AUTH_HEADERS,
    )
    assert response.status_code == 503
    assert response.json()["error"]["code"] == "database_unavailable"


def test_feedback_endpoint_checks_database(client):
    response = client.post(
        "/api/v1/feedback",
        headers=AUTH_HEADERS,
        json={"message_id": str(uuid4()), "helpful": True},
    )
    assert response.status_code == 503
    assert response.json()["error"]["code"] == "database_unavailable"


def test_category_override_endpoint_requires_authentication(client):
    response = client.patch(
        f"/api/v1/conversations/{uuid4()}/category",
        json={"category_slug": "family"},
    )
    assert response.status_code == 401
    assert response.json()["error"]["code"] == "unauthorized"


def test_cors_allows_category_override_patch(client):
    response = client.options(
        f"/api/v1/conversations/{uuid4()}/category",
        headers={
            "Origin": "http://localhost:5173",
            "Access-Control-Request-Method": "PATCH",
            "Access-Control-Request-Headers": "authorization,content-type",
        },
    )

    assert response.status_code == 200
    assert "PATCH" in response.headers["access-control-allow-methods"]


def test_chat_endpoint_checks_database(client):
    response = client.post(
        "/api/v1/chat",
        headers=AUTH_HEADERS,
        json={"question": "How can I understand my tenant rights?", "language": "en"},
    )
    assert response.status_code == 503
    assert response.json()["error"]["code"] == "database_unavailable"


def test_service_errors_use_standard_response(client, monkeypatch):
    async def invalid_cursor(*_args):
        raise ServiceError(422, "invalid_cursor", "The pagination cursor is invalid.")

    async def fake_database_session():
        yield object()

    monkeypatch.setattr(ConversationService, "list", invalid_cursor)
    client.app.dependency_overrides[get_db_session] = fake_database_session
    response = client.get(
        "/api/v1/conversations?cursor=invalid",
        headers=AUTH_HEADERS,
    )

    assert response.status_code == 422
    assert response.json()["error"]["code"] == "invalid_cursor"
