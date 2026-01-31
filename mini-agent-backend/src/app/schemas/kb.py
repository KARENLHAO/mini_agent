from __future__ import annotations

from datetime import datetime
from pydantic import BaseModel


class KBFileOut(BaseModel):
    id: str
    name: str
    size: int
    mime: str
    created_at: datetime
