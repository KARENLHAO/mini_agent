from __future__ import annotations

from typing import Any, Dict, List

from app.mcp_server.registry import MCPTool
from app.mcp_server.mcp.client import MCPClient


async def load_mcp_tools(client: MCPClient) -> List[MCPTool]:
    tools: List[MCPTool] = []
    raw = await client.list_tools()
    for item in raw:
        name = item.get("name")
        if not name:
            continue

        async def _invoke(args: Dict[str, Any], tool_name=name):
            return await client.call_tool(tool_name, args)

        tools.append(
            MCPTool(
                name=name,
                description=item.get("description", "MCP tool"),
                input_schema=item.get("input_schema", {"type": "object"}),
                invoke=_invoke,
            )
        )
    return tools
