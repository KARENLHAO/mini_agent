from __future__ import annotations

import asyncio
from typing import Any, Dict, Tuple

from app.mcp_server.registry import Tool


class ToolRunner:
    async def run(self, tool: Tool, args: Dict[str, Any]) -> Tuple[bool, Any]:
        try:
            result = tool.invoke(args)
            if asyncio.iscoroutine(result):
                result = await result
            return True, result
        except Exception as exc:  # pragma: no cover
            return False, str(exc)
