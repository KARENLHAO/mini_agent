from __future__ import annotations

import asyncio
import json
import uuid
from datetime import datetime
from typing import Any, AsyncIterator, Dict, List, Optional

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.db.models import Message
from app.db.models_files import ConversationFile, FileRecord
from app.llm.client import LLMRouter
from app.llm.prompt_builder import build_agent_prompt
from app.rag.retriever import retrieve
from app.skills.indexer import SkillIndex
from app.services.artifact_registry import ArtifactRegistry, build_preview_block
from app.mcp_server.registry import ToolRegistry
from app.mcp_server.local_loader import LocalToolLoader
from app.mcp_server.runner import ToolRunner
from app.mcp_server.mcp.client import MCPClient
from app.mcp_server.mcp.adapters import load_mcp_tools


class NoopTrace:
    def end(self, **kwargs):
        return None

    def generation(self, **kwargs):
        return None

    def span(self, **kwargs):
        return None


class Observability:
    def __init__(self) -> None:
        self.enabled = (
            settings.langfuse_enabled
            and settings.langfuse_public_key
            and settings.langfuse_secret_key
        )
        self.client = None
        if self.enabled:
            try:
                from langfuse import Langfuse

                self.client = Langfuse(
                    public_key=settings.langfuse_public_key,
                    secret_key=settings.langfuse_secret_key,
                    host=settings.langfuse_host or None,
                )
            except Exception:
                self.enabled = False
                self.client = None

    def trace(self, name: str, metadata: Optional[Dict[str, Any]] = None):
        if not self.enabled or not self.client:
            return NoopTrace()
        return self.client.trace(name=name, metadata=metadata or {})


class AgentService:
    def __init__(self) -> None:
        self._llm: Optional[LLMRouter] = None
        self._tools: Optional[ToolRegistry] = None
        self._runner = ToolRunner()
        self._obs = Observability()
        self._skills = SkillIndex()
        self._local_tools = LocalToolLoader()
        self._tools_signature = ""

    def _get_llm(self) -> LLMRouter:
        if self._llm is None:
            self._llm = LLMRouter()
        return self._llm

    async def _get_registry(self) -> ToolRegistry:
        local_tools, signature = self._local_tools.load()
        if self._tools is None or signature != self._tools_signature:
            registry = ToolRegistry()
            for tool in local_tools:
                registry.register(tool)
            mcp_client = MCPClient()
            mcp_tools = await load_mcp_tools(mcp_client)
            for tool in mcp_tools:
                registry.register(tool)

            self._tools = registry
            self._tools_signature = signature
        return self._tools

    async def _decide_action(
        self,
        prompt: str,
        *,
        temperature: float,
    ) -> Dict[str, Any]:
        # If no API key for gemini, fallback to mock response
        if (settings.llm_provider or "").lower() == "gemini" and not settings.llm_api_key:
            return {"type": "final", "content": f"（mock）{prompt[-200:]}"}

        client = self._get_llm().get_client()
        content = await client.generate_text(prompt, temperature=temperature)

        text = content.strip()
        # Extract JSON object from response
        if text.startswith("```"):
            text = text.strip("`")
        start = text.find("{")
        end = text.rfind("}")
        if start == -1 or end == -1:
            raise ValueError("Model output is not JSON")
        return json.loads(text[start : end + 1])

    async def stream_chat(
        self,
        *,
        db: AsyncSession,
        conversation_id: str,
        user_message: str,
        history: List[Dict[str, str]],
        attached_file_ids: List[str],
        temperature: float,
        max_steps: int,
    ) -> AsyncIterator[Dict[str, Any]]:
        trace = self._obs.trace("chat", metadata={"conversation_id": conversation_id})

        registry = await self._get_registry()
        tools = [
            {
                "name": t.name,
                "description": t.description,
                "input_schema": t.input_schema,
            }
            for t in registry.list_tools()
        ]

        rag_items = []
        try:
            rag_items = retrieve(
                user_message, attached_file_ids=attached_file_ids, top_k=12, rerank_top_n=6
            )
        except Exception:
            rag_items = []

        tool_outputs: List[Dict[str, Any]] = []
        assistant_text_parts: List[str] = []

        skill_doc = self._skills.find_best(user_message)
        attached_files = await self._load_conversation_files(db, conversation_id)

        for step in range(max_steps):
            prompt = build_agent_prompt(
                user_message=user_message,
                history=history,
                rag_items=rag_items,
                tool_outputs=tool_outputs,
                tools=tools,
                attached_files=attached_files,
                skill_name=skill_doc.name if skill_doc else None,
                skill_content=skill_doc.content if skill_doc else None,
                skill_tools=skill_doc.tools if skill_doc else None,
            )

            action = await self._decide_action(prompt, temperature=temperature)
            if action.get("type") == "tool_call":
                call_id = str(uuid.uuid4())
                tool_name = action.get("name")
                arguments = action.get("arguments", {}) or {}

                yield {
                    "event": "tool_call",
                    "data": {"call_id": call_id, "name": tool_name, "arguments": arguments},
                }

                await self._save_tool_event(
                    db,
                    conversation_id,
                    {"type": "tool_call", "call_id": call_id, "name": tool_name, "arguments": arguments},
                )

                tool = registry.get(tool_name or "")
                if not tool:
                    error = f"Tool not found: {tool_name}"
                    yield {
                        "event": "tool_result",
                        "data": {"call_id": call_id, "error": error},
                    }
                    await self._save_tool_event(
                        db,
                        conversation_id,
                        {"type": "tool_result", "call_id": call_id, "error": error},
                    )
                    tool_outputs.append({"call_id": call_id, "error": error})
                    continue

                arguments = self._auto_fill_file_id(
                    tool_name or "", arguments, attached_files, conversation_id
                )
                ok, result = await self._runner.run(tool, arguments)
                if ok:
                    message_id = str(uuid.uuid4())
                    attachments = await self._handle_attachments(
                        db=db,
                        conversation_id=conversation_id,
                        message_id=message_id,
                        tool_name=tool_name or "",
                        result=result,
                    )
                    if attachments:
                        if isinstance(result, dict):
                            if isinstance(result.get("data"), dict):
                                result["data"]["attachments"] = attachments
                            else:
                                result["attachments"] = attachments
                        yield {"event": "tool_attachments", "data": {"call_id": call_id, "attachments": attachments}}

                    payload = {"type": "tool_result", "call_id": call_id, "result": result}
                    if attachments:
                        payload["attachments"] = attachments

                    yield {"event": "tool_result", "data": {"call_id": call_id, "result": result, "attachments": attachments}}
                    await self._save_tool_event(db, conversation_id, payload, message_id=message_id)

                    tool_outputs.append({"call_id": call_id, "name": tool_name, "result": result})
                    preview_block = build_preview_block(attachments or [])
                    if preview_block:
                        tool_outputs.append(preview_block)
                else:
                    yield {"event": "tool_result", "data": {"call_id": call_id, "error": result}}
                    await self._save_tool_event(
                        db,
                        conversation_id,
                        {"type": "tool_result", "call_id": call_id, "error": result},
                    )
                    tool_outputs.append({"call_id": call_id, "name": tool_name, "error": result})

                continue

            if action.get("type") == "final":
                content = action.get("content", "")
                async for chunk in self._stream_text(content):
                    assistant_text_parts.append(chunk)
                    yield {"event": "message_delta", "data": {"text": chunk}}
                await self._save_assistant_message(
                    db, conversation_id, "".join(assistant_text_parts)
                )
                trace.end(output="".join(assistant_text_parts))
                return

            # unknown output
            raise ValueError("Model output type must be tool_call or final")

        # max steps reached
        raise RuntimeError("Max steps reached without final response")

    async def _save_tool_event(
        self,
        db: AsyncSession,
        conversation_id: str,
        payload: Dict[str, Any],
        *,
        message_id: Optional[str] = None,
    ) -> None:
        msg = Message(
            id=message_id or str(uuid.uuid4()),
            conversation_id=conversation_id,
            role="tool",
            content=json.dumps(payload, ensure_ascii=False),
        )
        db.add(msg)
        await db.commit()
        return None

    async def _handle_attachments(
        self,
        *,
        db: AsyncSession,
        conversation_id: str,
        message_id: str,
        tool_name: str,
        result: Any,
    ) -> List[Dict[str, Any]]:
        if not isinstance(result, dict):
            return []
        artifacts = None
        if "artifacts" in result:
            artifacts = result.get("artifacts")
        if "data" in result and isinstance(result["data"], dict):
            artifacts = result["data"].get("artifacts", artifacts)
        if not artifacts:
            return []

        registry = ArtifactRegistry(db)
        attachments = await registry.register_artifacts(
            user_id="default",
            conversation_id=conversation_id,
            message_id=message_id,
            tool_name=tool_name,
            artifacts=artifacts,
        )
        return attachments

    async def _save_assistant_message(self, db: AsyncSession, conversation_id: str, content: str) -> None:
        if not content:
            return
        msg = Message(
            conversation_id=conversation_id,
            role="assistant",
            content=content,
        )
        db.add(msg)
        await db.commit()

    async def _load_conversation_files(
        self, db: AsyncSession, conversation_id: str
    ) -> List[Dict[str, Any]]:
        rs = await db.execute(
            select(FileRecord, ConversationFile)
            .join(ConversationFile, FileRecord.file_id == ConversationFile.file_id)
            .where(ConversationFile.conversation_id == conversation_id)
            .order_by(ConversationFile.created_at.desc())
        )
        files_out: List[Dict[str, Any]] = []
        for file_row, convo_row in rs.all():
            files_out.append(
                {
                    "file_id": file_row.file_id,
                    "name": file_row.name,
                    "mime": file_row.mime,
                    "size_bytes": file_row.size_bytes,
                    "preview_status": file_row.preview_status,
                    "role": convo_row.role,
                    "tool_name": convo_row.tool_name,
                }
            )
        return files_out

    def _auto_fill_file_id(
        self,
        tool_name: str,
        arguments: Dict[str, Any],
        attached_files: List[Dict[str, Any]],
        conversation_id: str,
    ) -> Dict[str, Any]:
        if arguments.get("file_id") or arguments.get("pdb_path") or arguments.get("pdb_text"):
            return arguments
        if not attached_files:
            return arguments

        if len(attached_files) == 1:
            arguments["file_id"] = attached_files[0].get("file_id")
            arguments.setdefault("conversation_id", conversation_id)
            return arguments

        tool_name_lower = (tool_name or "").lower()
        if "pdb" in tool_name_lower or "fasta" in tool_name_lower:
            for item in attached_files:
                name = (item.get("name") or "").lower()
                if name.endswith((".pdb", ".cif", ".mmcif")):
                    arguments["file_id"] = item.get("file_id")
                    arguments.setdefault("conversation_id", conversation_id)
                    return arguments

        return arguments

    async def _stream_text(self, text: str, chunk_size: int = 24) -> AsyncIterator[str]:
        if not text:
            return
        for i in range(0, len(text), chunk_size):
            yield text[i : i + chunk_size]
            await asyncio.sleep(0)
