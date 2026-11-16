from collections.abc import AsyncIterator

from google import genai
from google.genai import errors, types
from pydantic import BaseModel

from app.services.llm.base import LLMMessage, LLMProviderError


class GeminiProvider:
    def __init__(self, api_key: str) -> None:
        self._client = genai.Client(api_key=api_key)

    async def generate(
        self,
        messages: list[LLMMessage],
        system_instruction: str,
    ) -> str:
        try:
            response = await self._client.aio.models.generate_content(
                model="gemini-2.5-flash",
                contents=self._contents(messages),
                config=self._config(system_instruction),
            )
        except errors.APIError as exc:
            raise LLMProviderError(
                "The language service is temporarily unavailable."
            ) from exc

        if not response.text:
            raise LLMProviderError("The language service returned an empty response.")
        return response.text

    async def generate_structured(
        self,
        messages: list[LLMMessage],
        system_instruction: str,
        response_schema: type[BaseModel],
    ) -> str:
        try:
            response = await self._client.aio.models.generate_content(
                model="gemini-2.5-flash",
                contents=self._contents(messages),
                config=self._config(system_instruction, response_schema),
            )
        except errors.APIError as exc:
            raise LLMProviderError(
                "The language service is temporarily unavailable."
            ) from exc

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
                model="gemini-2.5-flash",
                contents=self._contents(messages),
                config=self._config(system_instruction),
            )
            async for response in stream:
                if response.text:
                    yield response.text
        except errors.APIError as exc:
            raise LLMProviderError(
                "The language service is temporarily unavailable."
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
        response_schema: type[BaseModel] | None = None,
    ) -> types.GenerateContentConfig:
        return types.GenerateContentConfig(
            system_instruction=system_instruction,
            temperature=0.2,
            max_output_tokens=1200,
            response_mime_type="application/json" if response_schema else None,
            response_schema=response_schema,
        )
