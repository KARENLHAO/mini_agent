from __future__ import annotations

import json
from typing import Any, AsyncIterator, Dict, List, Optional

import httpx

from app.core.config import settings


class GeminiHTTPClient:
    """
    Gemini REST Streaming:
      POST https://generativelanguage.googleapis.com/v1beta/models/{model}:streamGenerateContent
      Header: x-goog-api-key: <key>
      Response: text/event-stream (SSE), lines like: data: {...}\n\n
    """

    def __init__(self) -> None:
        if not settings.llm_api_key:
            raise RuntimeError("LLM_API_KEY is empty for provider=gemini.")

        self.base_url = settings.llm_base_url.rstrip("/")
        self.model = settings.llm_model
        self.headers = {
            "x-goog-api-key": settings.llm_api_key,
            "Content-Type": "application/json",
        }

    async def stream_generate_content(
        self,
        contents: List[Dict[str, Any]],
        *,
        temperature: float = 0.2,
        max_output_tokens: Optional[int] = None,
        system_instruction: Optional[str] = None,
    ) -> AsyncIterator[str]:
        url = f"{self.base_url}/v1beta/models/{self.model}:streamGenerateContent"

        body: Dict[str, Any] = {
            "contents": contents,
            "generationConfig": {
                "temperature": temperature,
            },
        }
        if max_output_tokens is not None:
            body["generationConfig"]["maxOutputTokens"] = max_output_tokens
        if system_instruction:
            body["systemInstruction"] = {"parts": [{"text": system_instruction}]}

        async with httpx.AsyncClient(timeout=None) as client:
            async with client.stream(
                "POST", url, headers=self.headers, json=body
            ) as resp:
                resp.raise_for_status()

                async for line in resp.aiter_lines():
                    if not line:
                        continue
                    # SSE: data: {...}
                    if not line.startswith("data:"):
                        continue

                    data_str = line[len("data:") :].strip()
                    if not data_str or data_str == "[DONE]":
                        continue

                    try:
                        payload = json.loads(data_str)
                    except json.JSONDecodeError:
                        continue

                    # 取流式增量文本
                    text = (
                        payload.get("candidates", [{}])[0]
                        .get("content", {})
                        .get("parts", [{}])[0]
                        .get("text")
                    )
                    if text:
                        yield text

    async def generate_content(
        self,
        contents: List[Dict[str, Any]],
        *,
        temperature: float = 0.2,
        max_output_tokens: Optional[int] = None,
        system_instruction: Optional[str] = None,
    ) -> str:
        url = f"{self.base_url}/v1beta/models/{self.model}:generateContent"

        body: Dict[str, Any] = {
            "contents": contents,
            "generationConfig": {"temperature": temperature},
        }
        if max_output_tokens is not None:
            body["generationConfig"]["maxOutputTokens"] = max_output_tokens
        if system_instruction:
            body["systemInstruction"] = {"parts": [{"text": system_instruction}]}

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
