from __future__ import annotations

from typing import Any, Dict
from pydantic import BaseModel


class ToolSpec(BaseModel):
    name: str
    description: str
    input_schema: Dict[str, Any]
