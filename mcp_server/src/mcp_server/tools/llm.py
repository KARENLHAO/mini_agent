from __future__ import annotations

import os
import uuid
from typing import Any, Dict, List

import httpx

from mcp_server.schemas import AnalyzeFastaInput, ToolError, ToolResponse
from mcp_server.utils.logging import get_logger

logger = get_logger(__name__)


def _summarize_fasta(fasta: str, max_len: int = 2000) -> str:
    seq = "".join([line.strip() for line in fasta.splitlines() if not line.startswith(">")])
    if len(seq) <= max_len:
        return fasta
    head = seq[:1000]
    tail = seq[-1000:]
    return f">truncated\n{head}...{tail}"


def _detect_properties(fasta: str) -> Dict[str, Any]:
    seq = "".join([line.strip() for line in fasta.splitlines() if not line.startswith(">")])
    return {
        "length": len(seq),
        "cys_count": seq.count("C"),
        "motifs_guess": ["Cys-rich" if seq.count("C") > 8 else "None"],
    }


def _build_prompt(fasta: str, style: str) -> str:
    instruction = "Provide a concise analysis of the sequence." if style == "brief" else "Provide a detailed analysis of the sequence."
    return f"{instruction}\n\nFASTA:\n{fasta}".strip()


def _llm_request(prompt: str, model: str | None = None) -> str:
    base_url = os.getenv("LLM_BASE_URL", "")
    api_key = os.getenv("LLM_API_KEY", "")
    default_model = os.getenv("LLM_MODEL", "")
    model = model or default_model

    if not base_url:
        # Fallback to Gemini if configured (reuse backend-style envs)
        gemini_key = os.getenv("GEMINI_API_KEY", "")
        if gemini_key:
            gemini_model = os.getenv("GEMINI_MODEL", "gemini-3-flash-preview")
            gemini_base = os.getenv(
                "GEMINI_BASE_URL", "https://generativelanguage.googleapis.com"
            ).rstrip("/")
            url = f"{gemini_base}/v1beta/models/{gemini_model}:generateContent"
            headers = {"x-goog-api-key": gemini_key, "Content-Type": "application/json"}
            body = {
                "contents": [{"role": "user", "parts": [{"text": prompt}]}],
                "generationConfig": {"temperature": 0.2},
            }
            resp = httpx.post(url, headers=headers, json=body, timeout=30)
            resp.raise_for_status()
            data = resp.json()
            return (
                data.get("candidates", [{}])[0]
                .get("content", {})
                .get("parts", [{}])[0]
                .get("text")
                or ""
            )
        # fallback mock
        return f"(mock) Analysis summary for prompt length {len(prompt)}"

    headers = {"Content-Type": "application/json"}
    if api_key:
        headers["Authorization"] = f"Bearer {api_key}"

    payload = {
        "model": model or "gpt-4o-mini",
        "messages": [
            {"role": "system", "content": "You are a bioinformatics assistant."},
            {"role": "user", "content": prompt},
        ],
        "temperature": 0.2,
    }

    resp = httpx.post(f"{base_url.rstrip('/')}/v1/chat/completions", headers=headers, json=payload, timeout=30)
    resp.raise_for_status()
    data = resp.json()
    return data["choices"][0]["message"]["content"]


def analyze_fasta_with_llm(payload: AnalyzeFastaInput) -> ToolResponse:
    trace_id = str(uuid.uuid4())
    if not payload.fasta:
        return ToolResponse(
            ok=False,
            data=None,
            error=ToolError(code="INVALID_INPUT", message="fasta required"),
            trace_id=trace_id,
        )

    try:
        summarized = _summarize_fasta(payload.fasta)
        prompt = _build_prompt(summarized, payload.prompt_style)
        analysis_text = _llm_request(prompt, payload.model)
        props = _detect_properties(payload.fasta)
        highlights = [
            f"Length: {props['length']}",
            f"Cys count: {props['cys_count']}",
        ]
        return ToolResponse(
            ok=True,
            data={
                "analysis_text": analysis_text,
                "highlights": highlights,
                "detected_properties": props,
            },
            error=None,
            trace_id=trace_id,
        )
    except httpx.TimeoutException:
        return ToolResponse(
            ok=False,
            data=None,
            error=ToolError(code="TIMEOUT", message="LLM request timeout"),
            trace_id=trace_id,
        )
    except Exception as exc:
        return ToolResponse(
            ok=False,
            data=None,
            error=ToolError(code="LLM_ERROR", message=str(exc)),
            trace_id=trace_id,
        )
