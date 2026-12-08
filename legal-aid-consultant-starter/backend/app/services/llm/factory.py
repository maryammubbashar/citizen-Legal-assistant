from app.core.config import Settings
from app.services.llm.base import LLMProvider
from app.services.llm.gemini import GeminiProvider


def create_llm_provider(settings: Settings) -> LLMProvider | None:
    if settings.llm_api_key is None:
        return None
    if settings.llm_provider == "gemini":
        return GeminiProvider(
            settings.llm_api_key.get_secret_value(),
            settings.llm_model,
        )
    raise ValueError(f"LLM_PROVIDER '{settings.llm_provider}' is not implemented.")
