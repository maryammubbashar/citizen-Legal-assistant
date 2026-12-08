import asyncio
from types import SimpleNamespace

from google.genai import errors

from app.core.config import Settings
from app.services.classification import CATEGORY_CLASSIFICATION_SCHEMA
from app.services.llm.base import LLMMessage
from app.services.llm.factory import create_llm_provider
from app.services.llm.gemini import GeminiProvider


class FakeModels:
    def __init__(self) -> None:
        self.calls: list[tuple[str, object]] = []

    async def generate_content(self, *, model, contents, config):
        self.calls.append((model, config))
        return SimpleNamespace(text="generated")

    async def generate_content_stream(self, *, model, contents, config):
        self.calls.append((model, config))
        return FakeStream()


class FakeStream:
    def __aiter__(self):
        async def responses():
            yield SimpleNamespace(text="first")
            yield SimpleNamespace(text=" second")

        return responses()


def test_gemini_uses_configured_model_for_generation_classification_and_streaming(
    monkeypatch,
):
    provider = GeminiProvider("test-key", "configured-model")
    models = FakeModels()
    monkeypatch.setattr(
        provider,
        "_client",
        SimpleNamespace(aio=SimpleNamespace(models=models)),
    )

    async def exercise_provider():
        messages = [LLMMessage(role="user", content="question")]
        assert await provider.generate(messages, "instruction") == "generated"
        assert (
            await provider.generate_structured(
                messages,
                "instruction",
                CATEGORY_CLASSIFICATION_SCHEMA,
            )
            == "generated"
        )
        chunks = [
            chunk
            async for chunk in provider.stream(messages, "instruction")
        ]
        return chunks

    assert asyncio.run(exercise_provider()) == ["first", " second"]
    assert [model for model, _ in models.calls] == [
        "configured-model",
        "configured-model",
        "configured-model",
    ]
    structured_config = models.calls[1][1]
    assert structured_config.response_mime_type == "application/json"
    assert structured_config.response_schema == CATEGORY_CLASSIFICATION_SCHEMA
    assert models.calls[0][1].response_schema is None


def test_gemini_retries_schema_rejection_without_schema():
    class RejectingModels(FakeModels):
        async def generate_content(self, *, model, contents, config):
            self.calls.append((model, config))
            if len(self.calls) == 1:
                raise errors.APIError(
                    400,
                    {
                        "status": "INVALID_ARGUMENT",
                        "message": "Unsupported response_schema",
                    },
                )
            return SimpleNamespace(text='{"category":"unknown","confidence":0.8}')

    provider = GeminiProvider("test-key", "configured-model")
    models = RejectingModels()
    provider._client = SimpleNamespace(aio=SimpleNamespace(models=models))

    async def exercise_provider():
        return await provider.generate_structured(
            [LLMMessage(role="user", content="question")],
            "instruction",
            CATEGORY_CLASSIFICATION_SCHEMA,
        )

    assert (
        asyncio.run(exercise_provider())
        == '{"category":"unknown","confidence":0.8}'
    )
    assert len(models.calls) == 2
    fallback_config = models.calls[1][1]
    assert fallback_config.response_mime_type == "application/json"
    assert fallback_config.response_schema is None


def test_llm_model_defaults_and_reads_environment(monkeypatch):
    assert Settings(_env_file=None).llm_model == "gemini-3.5-flash-lite"
    monkeypatch.setenv("LLM_MODEL", "custom-model")
    assert Settings(_env_file=None).llm_model == "custom-model"


def test_factory_passes_configured_model_to_gemini(monkeypatch):
    created = {}

    def fake_provider(api_key, model):
        created["api_key"] = api_key
        created["model"] = model
        return object()

    monkeypatch.setattr("app.services.llm.factory.GeminiProvider", fake_provider)
    provider = create_llm_provider(
        Settings(
            _env_file=None,
            llm_api_key="placeholder-api-key",
            llm_model="configured-model",
        )
    )

    assert provider is not None
    assert created == {
        "api_key": "placeholder-api-key",
        "model": "configured-model",
    }
