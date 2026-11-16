from types import SimpleNamespace
from uuid import UUID

import pytest
from fastapi.testclient import TestClient

from app.core.config import Settings
from app.main import create_app

TEST_USER_ID = UUID("f0c2e0c3-0c8b-4e8a-b0a2-07ff73ee46f6")


class FakeSupabaseAuth:
    async def get_user(self, token: str) -> SimpleNamespace:
        assert token == "valid-test-token"
        return SimpleNamespace(user=SimpleNamespace(id=str(TEST_USER_ID)))


class FakeSupabase:
    auth = FakeSupabaseAuth()


@pytest.fixture
def client():
    settings = Settings(
        _env_file=None,
        env="test",
        database_url=None,
        supabase_url=None,
        supabase_anon_key=None,
        supabase_service_role_key=None,
        llm_api_key=None,
    )
    app = create_app(settings)
    with TestClient(app) as test_client:
        test_client.app.state.supabase = FakeSupabase()
        yield test_client
