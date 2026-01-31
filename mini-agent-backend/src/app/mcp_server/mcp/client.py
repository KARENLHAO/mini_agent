from __future__ import annotations

import json
from typing import Any, Dict, List

from app.core.config import settings


class MCPClient:
    """Lightweight MCP client wrapper.

    This is a minimal skeleton that can be extended when MCP SDK is available.
    """

    def __init__(self) -> None:
        self.servers = self._load_servers()

    def _load_servers(self) -> List[Dict[str, Any]]:
        if not settings.mcp_servers:
            return []
        try:
            data = json.loads(settings.mcp_servers)
            if isinstance(data, list):
                return data
        except Exception:
            return []
        return []

    async def list_tools(self) -> List[Dict[str, Any]]:
        # TODO: integrate with MCP SDK
        return []

    async def call_tool(self, tool_name: str, arguments: Dict[str, Any]) -> Any:
        raise RuntimeError("MCP client not configured")
