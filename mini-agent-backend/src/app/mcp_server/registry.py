from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Awaitable, Callable, Dict, List, Optional


ToolInvoke = Callable[[Dict[str, Any]], Awaitable[Any] | Any]


@dataclass
class Tool:
    name: str
    description: str
    input_schema: Dict[str, Any]
    invoke: ToolInvoke


class ToolRegistry:
    def __init__(self) -> None:
        self._tools: Dict[str, Tool] = {}

    def register(self, tool: Tool) -> None:
        self._tools[tool.name] = tool

    def get(self, name: str) -> Optional[Tool]:
        return self._tools.get(name)

    def list_tools(self) -> List[Tool]:
        return list(self._tools.values())


class SkillTool(Tool):
    pass


class MCPTool(Tool):
    pass
