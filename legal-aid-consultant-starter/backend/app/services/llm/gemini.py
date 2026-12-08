from collections.abc import AsyncIterator

from google import genai
from google.genai import errors, types

from app.services.llm.base import LLMMessage, LLMProviderError


class GeminiProvider:
    def __init__(self, api_key: str, model: str) -> None:
        self._client = genai.Client(api_key=api_key)
        self._model = model

    async def generate(
        self,
        messages: list[LLMMessage],
        system_instruction: str,
    ) -> str:
        try:
            response = await self._client.aio.models.generate_content(
                model=self._model,
                contents=self._contents(messages),
                config=self._config(system_instruction),
            )
        except errors.APIError as exc:
            raise LLMProviderError(
                f"Gemini API error ({exc.code} {exc.status}): {exc.message}"
            ) from exc

        if not response.text:
            raise LLMProviderError("The language service returned an empty response.")
        return response.text

    async def generate_structured(
        self,
        messages: list[LLMMessage],
        system_instruction: str,
        response_schema: dict[str, object],
    ) -> str:
        try:
            response = await self._client.aio.models.generate_content(
                model=self._model,
                contents=self._contents(messages),
                config=self._config(system_instruction, response_schema),
            )
        except errors.APIError as exc:
            if not self._is_schema_rejection(exc):
                raise LLMProviderError(
                    f"Gemini API error ({exc.code} {exc.status}): {exc.message}"
                ) from exc

            try:
                response = await self._client.aio.models.generate_content(
                    model=self._model,
                    contents=self._contents(messages),
                    config=self._config(system_instruction, json_response=True),
                )
            except errors.APIError as retry_exc:
                raise LLMProviderError(
                    f"Gemini API error ({retry_exc.code} {retry_exc.status}): "
                    f"{retry_exc.message}"
                ) from retry_exc

        if not response.text:
            raise LLMProviderError("The language service returned an empty response.")
        return response.text

    async def stream(
        self,
        messages: list[LLMMessage],
        system_instruction: str,
    ) -> AsyncIterator[str]:
        try:
            stream = await self._client.aio.models.generate_content_stream(
                model=self._model,
                contents=self._contents(messages),
                config=self._config(system_instruction),
            )
            async for response in stream:
                if response.text:
                    yield response.text
        except errors.APIError as exc:
            raise LLMProviderError(
                f"Gemini API error ({exc.code} {exc.status}): {exc.message}"
            ) from exc

    def close(self) -> None:
        self._client.close()

    @staticmethod
    def _contents(messages: list[LLMMessage]) -> list[types.Content]:
        return [
            types.Content(
                role="model" if message.role == "assistant" else "user",
                parts=[types.Part(text=message.content)],
            )
            for message in messages
        ]

    @staticmethod
    def _config(
        system_instruction: str,
        response_schema: dict[str, object] | None = None,
        *,
        json_response: bool = False,
    ) -> types.GenerateContentConfig:
        return types.GenerateContentConfig(
            system_instruction=system_instruction,
            temperature=0.2,
            max_output_tokens=1200,
            response_mime_type=(
                "application/json"
                if response_schema is not None or json_response
                else None
            ),
            response_schema=response_schema,
        )

    @staticmethod
    def _is_schema_rejection(exc: errors.APIError) -> bool:
        return (
            exc.code == 400
            and exc.status == "INVALID_ARGUMENT"
            and "schema" in (exc.message or "").lower()
        )
