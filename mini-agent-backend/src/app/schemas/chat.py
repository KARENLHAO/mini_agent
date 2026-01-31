from __future__ import annotations

from typing import List, Optional

from pydantic import BaseModel, Field


class ChatSettings(BaseModel):
    temperature: float = 0.2
    max_steps: int = 6


class ChatRequest(BaseModel):
    conversation_id: Optional[str] = Field(default=None)
    message: str
    attached_file_ids: List[str] = []
    settings: ChatSettings = ChatSettings()
