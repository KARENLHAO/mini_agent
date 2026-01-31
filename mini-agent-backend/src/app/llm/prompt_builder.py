from __future__ import annotations

from typing import Any, Dict, List


def format_tools(tools: List[Dict[str, Any]]) -> str:
    lines = []
    for tool in tools:
        lines.append(
            f"- {tool['name']}: {tool['description']}\n  input_schema: {tool['input_schema']}"
        )
    return "\n".join(lines) if lines else "(no tools)"


def format_history(history: List[Dict[str, str]]) -> str:
    lines = []
    for msg in history:
        role = msg.get("role", "")
        content = msg.get("content", "")
        lines.append(f"[{role}] {content}")
    return "\n".join(lines) if lines else "(no prior messages)"


def format_files(files: List[Dict[str, Any]]) -> str:
    if not files:
        return "(no attached files)"
    lines = []
    for item in files:
        lines.append(
            "file_id={file_id} | name={name} | mime={mime} | size={size} | role={role} | preview={preview}".format(
                file_id=item.get("file_id"),
                name=item.get("name"),
                mime=item.get("mime"),
                size=item.get("size_bytes"),
                role=item.get("role"),
                preview=item.get("preview_status"),
            )
        )
    return "\n".join(lines)


def format_rag(rag_items: List[Dict[str, Any]]) -> str:
    if not rag_items:
        return "(no retrieved context)"
    blocks = []
    for item in rag_items:
        blocks.append(
            f"[file_id={item.get('file_id')}, filename={item.get('filename')}, chunk_id={item.get('chunk_id')}, score={item.get('score')}]\n{item.get('text')}"
        )
    return "\n\n".join(blocks)


def build_agent_prompt(
    *,
    user_message: str,
    history: List[Dict[str, str]],
    rag_items: List[Dict[str, Any]],
    tool_outputs: List[Dict[str, Any]],
    tools: List[Dict[str, Any]],
    attached_files: List[Dict[str, Any]] | None = None,
    skill_name: str | None = None,
    skill_content: str | None = None,
    skill_tools: List[str] | None = None,
) -> str:
    tool_outputs_text = (
        "\n".join([str(x) for x in tool_outputs]) if tool_outputs else "(none)"
    )
    skill_block = ""
    if skill_content:
        tools_hint = (
            f"Recommended tools: {', '.join(skill_tools or [])}"
            if skill_tools
            else ""
        )
        skill_block = (
            f"### Relevant Skill: {skill_name or 'unknown'}\n"
            f"{tools_hint}\n\n"
            f"{skill_content}"
        ).strip()

    return f"""You are a helpful agent. Use retrieved context when available. If you don't know, say you don't know.
You MUST respond with a single-line JSON object.
If you need to use a tool, respond with: {{"type":"tool_call","name":"tool_name","arguments":{{...}}}}
If you can answer directly, respond with: {{"type":"final","content":"..."}}
Do NOT include any extra text.
The user does NOT know tool names. You must choose the correct tool based on the request and available tools.
If a tool requires a file_id, use one from "Attached Files". If no suitable file is attached, ask the user to attach it.

Available tools:
{format_tools(tools)}

Attached Files:
{format_files(attached_files or [])}

Conversation history:
{format_history(history)}

### Retrieved Context
{format_rag(rag_items)}

{skill_block}

Tool outputs so far:
{tool_outputs_text}

User message:
{user_message}
""".strip()
