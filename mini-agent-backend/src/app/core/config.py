# mini-agent-backend/src/app/core/config.py
from __future__ import annotations

import json
from pathlib import Path
from typing import List

from pydantic import AliasChoices, Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    # 统一读 .env：支持根目录 .env 或 env/.env
    model_config = SettingsConfigDict(
        env_file=(".env", "env/.env"),
        env_file_encoding="utf-8",
        extra="ignore",
        case_sensitive=False,
    )

    # Storage
    sqlite_path: str = Field(
        default="./data/sqlite/app.db", validation_alias="SQLITE_PATH"
    )
    kb_dir: str = Field(default="./data/kb", validation_alias="KB_DIR")
    chroma_dir: str = Field(default="./data/chroma", validation_alias="CHROMA_DIR")
    skills_dir: str = Field(default="../skills", validation_alias="SKILLS_DIR")
    tools_dir: str = Field(default="../tools", validation_alias="TOOLS_DIR")

    # RAG models
    bge_embed_model: str = Field(
        default="BAAI/bge-m3", validation_alias="BGE_EMBED_MODEL"
    )
    bge_rerank_model: str = Field(
        default="BAAI/bge-reranker-base", validation_alias="BGE_RERANK_MODEL"
    )

    # ✅ 用 str 接收环境变量，避免 List[str] 的 json.loads 解析问题
    allowed_origins: str = Field(
        default="http://localhost:5173,http://127.0.0.1:5173,*",
        validation_alias="ALLOWED_ORIGINS",
    )

    # LLM (provider-agnostic)
    # LLM_PROVIDER: gemini | openai | openai-compatible
    llm_provider: str = Field(
        default="gemini", validation_alias=AliasChoices("LLM_PROVIDER", "GEMINI_PROVIDER")
    )
    # API Key (optional for some local providers)
    llm_api_key: str = Field(
        default="",
        validation_alias=AliasChoices("LLM_API_KEY", "GEMINI_API_KEY"),
    )
    # Model id (provider-specific)
    llm_model: str = Field(
        default="gemini-3-flash-preview",
        validation_alias=AliasChoices("LLM_MODEL", "GEMINI_MODEL"),
    )
    # Base URL (provider-specific)
    # Gemini default: https://generativelanguage.googleapis.com
    llm_base_url: str = Field(
        default="https://generativelanguage.googleapis.com",
        validation_alias=AliasChoices("LLM_BASE_URL", "GEMINI_BASE_URL"),
    )

    # Web search (optional)
    serper_api_key: str = Field(default="", validation_alias="SERPER_API_KEY")
    tavily_api_key: str = Field(default="", validation_alias="TAVILY_API_KEY")
    brave_search_api_key: str = Field(default="", validation_alias="BRAVE_SEARCH_API_KEY")

    # MCP (optional) - JSON string list
    mcp_servers: str = Field(default="", validation_alias="MCP_SERVERS")

    # Langfuse (optional)
    langfuse_enabled: bool = Field(default=False, validation_alias="LANGFUSE_ENABLED")
    langfuse_public_key: str = Field(default="", validation_alias="LANGFUSE_PUBLIC_KEY")
    langfuse_secret_key: str = Field(default="", validation_alias="LANGFUSE_SECRET_KEY")
    langfuse_host: str = Field(default="", validation_alias="LANGFUSE_HOST")

    def ensure_dirs(self) -> None:
        sqlite_p = Path(self.sqlite_path)
        sqlite_p.parent.mkdir(parents=True, exist_ok=True)
        Path(self.kb_dir).mkdir(parents=True, exist_ok=True)
        Path(self.chroma_dir).mkdir(parents=True, exist_ok=True)
        Path("./data/artifacts").mkdir(parents=True, exist_ok=True)

    def allowed_origins_list(self) -> List[str]:
        """
        支持三种写法：
        1) ALLOWED_ORIGINS=*
        2) ALLOWED_ORIGINS=http://a,http://b
        3) ALLOWED_ORIGINS=["http://a","http://b"]
        空值 -> ["*"]
        """
        raw = (self.allowed_origins or "").strip()
        if not raw:
            return ["*"]

        if raw.startswith("["):
            try:
                arr = json.loads(raw)
                if isinstance(arr, list) and arr:
                    out = [str(x).strip() for x in arr if str(x).strip()]
                    return out or ["*"]
            except Exception:
                pass

        parts = [x.strip() for x in raw.split(",") if x.strip()]
        return parts or ["*"]


settings = Settings()
