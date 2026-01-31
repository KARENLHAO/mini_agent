from __future__ import annotations

import json
from typing import Any, Dict, Optional, Protocol

import httpx

from app.core.config import settings


class BaseLLMClient(Protocol):
    async def generate_text(
        self,
        prompt: str,
        *,
        temperature: float = 0.2,
        max_output_tokens: Optional[int] = None,
    ) -> str:
        ...


class GeminiClient:
    def __init__(self) -> None:
        if not settings.llm_api_key:
            raise RuntimeError("LLM_API_KEY is empty for provider=gemini.")

        self.base_url = settings.llm_base_url.rstrip("/")
        self.model = settings.llm_model
        self.headers = {
            "x-goog-api-key": settings.llm_api_key,
            "Content-Type": "application/json",
        }

    async def generate_text(
        self,
        prompt: str,
        *,
        temperature: float = 0.2,
        max_output_tokens: Optional[int] = None,
    ) -> str:
        url = f"{self.base_url}/v1beta/models/{self.model}:generateContent"
        body: Dict[str, Any] = {
            "contents": [{"role": "user", "parts": [{"text": prompt}]}],
            "generationConfig": {"temperature": temperature},
        }
        if max_output_tokens is not None:
            body["generationConfig"]["maxOutputTokens"] = max_output_tokens

        async with httpx.AsyncClient(timeout=60) as client:
            resp = await client.post(url, headers=self.headers, json=body)
            resp.raise_for_status()
            payload = resp.json()

        text = (
            payload.get("candidates", [{}])[0]
            .get("content", {})
            .get("parts", [{}])[0]
            .get("text")
        )
        return text or ""


class OpenAIClient:
    def __init__(self) -> None:
        self.base_url = (settings.llm_base_url or "https://api.openai.com").rstrip("/")
        self.model = settings.llm_model or "gpt-4o-mini"
        self.headers = {"Content-Type": "application/json"}
        if settings.llm_api_key:
            self.headers["Authorization"] = f"Bearer {settings.llm_api_key}"

    def _chat_completions_url(self) -> str:
        base = self.base_url.rstrip("/")
        if base.endswith("/chat/completions"):
            return base
        if base.endswith("/v1"):
            return f"{base}/chat/completions"
        return f"{base}/v1/chat/completions"

    async def generate_text(
        self,
        prompt: str,
        *,
        temperature: float = 0.2,
        max_output_tokens: Optional[int] = None,
    ) -> str:
        url = self._chat_completions_url()
        body: Dict[str, Any] = {
            "model": self.model,
            "messages": [{"role": "user", "content": prompt}],
            "temperature": temperature,
        }
        if max_output_tokens is not None:
            body["max_tokens"] = max_output_tokens

        async with httpx.AsyncClient(timeout=60) as client:
            resp = await client.post(url, headers=self.headers, json=body)
            resp.raise_for_status()
            payload = resp.json()

        text = (
            payload.get("choices", [{}])[0]
            .get("message", {})
            .get("content")
        )
        return text or ""


class LLMRouter:
    def __init__(self) -> None:
        self._provider: str = ""
        self._client: Optional[BaseLLMClient] = None

    def get_client(self) -> BaseLLMClient:
        provider = (settings.llm_provider or "gemini").strip().lower()
        if self._client is None or provider != self._provider:
            if provider in {"openai", "openai-compatible", "openai_compatible"}:
                self._client = OpenAIClient()
            elif provider == "gemini":
                self._client = GeminiClient()
            else:
                raise RuntimeError(f"Unsupported LLM_PROVIDER: {settings.llm_provider}")
            self._provider = provider
        return self._client
