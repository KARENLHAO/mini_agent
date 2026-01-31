## 0. 结论版选型（2–3 天优先）

### 你当前环境约束

* GPU：RTX 3060（足够跑中文 embedding + reranker）
* LLM：Gemini（你有 `gemini-3-flash-preview` key）
* 开发：Docker + devcontainer + Miniforge

### 最小可用、最快落地的组合

1. **后端框架**：FastAPI + Uvicorn（SSE 流式）
2. **编排（Orchestration）**：先用“轻量循环 + JSON 工具调用协议”，避免一开始上 LangGraph（LangGraph 适合复杂状态机，但会增加工程量） ([LangChain 文档][1])
3. **RAG**：Chroma（本地持久化，适合 2–3 天内上线） ([GitHub][2])
4. **Embedding / Rerank**：BGE（FlagEmbedding）+ bge-reranker（GPU 3060 可用） ([GitHub][3])
5. **联网搜索聚合（补全你提的“再给两个”）**：在 Serper/Google 之外，建议加 **Tavily** 与 **Brave Search API**（两者都有面向 agent 的稳定 API） ([serper.dev][4])
6. **MCP**：采用 MCP 官方规范 + Python SDK（支持 stdio / SSE / Streamable HTTP），你的后端作为 **MCP Client** 去调用外部 MCP Server ([模型上下文协议][5])
7. **Skill**：你自己定义一套“本地工具插件规范”（Python 模块 + JSON schema），与 MCP 工具统一抽象为 `Tool`
8. **可观测性**：Langfuse（2–3 天可先接最小埋点） ([Langfuse][6])
9. **LLM Gateway（可选）**：One-API / New-API 用于后续统一多模型与额度治理（不影响先跑通 Gemini） ([GitHub][7])
10. **Gemini 流式**：Gemini API 支持 `streamGenerateContent`（SSE） ([Google AI for Developers][8])

---

## 1. 核心架构：Skill + MCP 双通道工具体系

### 1.1 统一工具抽象

后端内部只认一种 `Tool` 抽象：

* `name`
* `description`
* `input_schema`（JSON Schema）
* `invoke(args) -> result`

实现上分两类：

* **SkillTool**：本地 Python 函数/模块（例如 p2smi、本地文件操作、你的业务 SDK 包装器）
* **MCPTool**：通过 MCP Client 调外部 MCP Server 的工具（例如 Git MCP、Filesystem MCP、你未来的 WeMol SDK MCP Server）

> 你问“mcp 可以连接 sdk 吗？”答案是可以：MCP Server 本质上就是“把任何数据源/功能封装成 tools/resources 暴露给 LLM 应用”。官方定义就是让服务器暴露数据与功能给 LLM 应用使用 ([GitHub][9])

---

## 2. 2–3 天工程计划（按可验收拆分）

### Day 1（P0：能聊、能流式、能记会话）

* FastAPI 启动 + `/health`
* 会话 CRUD：SQLite 存 `Conversation/Message`
* `/chat/stream`：SSE 输出（assistant 增量）
* Gemini HTTP 调用（支持 `streamGenerateContent` SSE）([Google AI for Developers][8])
* Tool 框架（只接 1–2 个 Skill mock 工具，先跑通“工具调用事件流”）

验收：前端发一句话，后端流式返回；工具调用能以事件形式插入消息流。

### Day 2（P1：RAG + KB 上传 + rerank）

* `/kb/files` 上传 md/txt，落盘
* Chroma 本地向量库持久化（collection：global + per-file）([GitHub][2])
* BGE embedding + reranker（FlagEmbedding）([GitHub][3])
* prompt 拼装：系统提示 + 最近对话 + 检索片段

验收：问“文档里 P0/P1/P2 是什么”，能返回引用片段，效果稳定。

### Day 3（P2：MCP + Web Search + 可观测性）

* MCP Client：连接 1 个 MCP server（先用官方示例 server 或你自己的 demo server）([模型上下文协议][10])
* Web Search Tool：Serper + Tavily + Brave（至少接 1 个跑通）([serper.dev][4])
* Langfuse 最小埋点：trace / generation / tool call ([Langfuse][6])

验收：工具可来自 Skill 或 MCP；能联网搜索并带来源；Langfuse 中可看到一次对话链路。

---

## 3. 后端目录结构（可直接照抄）

```text
mini-agent-backend/
├─ docker/
│  ├─ Dockerfile
│  └─ docker-compose.yml
├─ env/
│  ├─ environment.yml
│  └─ .env.example
├─ data/
│  ├─ sqlite/                 # SQLite 数据文件挂载
│  ├─ kb/                     # 上传的 md/txt
│  └─ chroma/                 # Chroma 持久化目录
├─ src/
│  └─ app/
│     ├─ main.py
│     ├─ core/
│     │  ├─ config.py
│     │  ├─ logging.py
│     │  └─ sse.py
│     ├─ db/
│     │  ├─ session.py
│     │  └─ models.py
│     ├─ schemas/
│     │  ├─ chat.py
│     │  ├─ kb.py
│     │  └─ tools.py
│     ├─ routers/
│     │  ├─ health.py
│     │  ├─ conversations.py
│     │  ├─ chat.py
│     │  └─ kb.py
│     ├─ services/
│     │  ├─ agent_service.py          # 编排主逻辑（RAG + tool loop）
│     │  ├─ memory_service.py         # 短期/长期记忆
│     │  └─ moderation_service.py     # 可选：内容安全
│     ├─ llm/
│     │  ├─ gemini_http.py            # 直接走 Gemini REST + SSE
│     │  └─ prompt_builder.py
│     ├─ rag/
│     │  ├─ indexer.py
│     │  ├─ retriever.py
│     │  └─ rerank.py
│     └─ tools/
│        ├─ registry.py               # ToolRegistry：Skill + MCP 汇总
│        ├─ runner.py                 # ToolRunner：统一调用 + 事件
│        ├─ skills/
│        │  ├─ __init__.py
│        │  ├─ p2smi_skill.py          # 示例：本地 skill
│        │  └─ time_skill.py
│        └─ mcp/
│           ├─ client.py              # MCP Client 封装
│           └─ adapters.py            # MCP tools -> Tool 适配
├─ pyproject.toml
└─ README.md
```

---

## 4. 环境配置（Miniforge + GPU 友好）

### 4.1 `env/environment.yml`（建议）

```yaml
name: mini-agent
channels:
  - conda-forge
  - pytorch
dependencies:
  - python=3.10
  - pip
  - pip:
      - fastapi
      - uvicorn[standard]
      - pydantic-settings
      - sqlalchemy
      - aiosqlite
      - httpx
      - python-multipart
      - orjson
      - chromadb
      - flagembedding
      - langfuse
      - mcp  # MCP Python SDK（如需版本锁定可后续 pin）
```

说明：

* Chroma 本地持久化即可，2–3 天不建议上 Milvus（Milvus 更偏企业级大规模）([milvus.io][11])
* BGE / reranker 用 FlagEmbedding 直接跑 ([GitHub][3])
* MCP Python SDK 官方提供，且支持多种 transport ([modelcontextprotocol.github.io][12])

### 4.2 `.env.example`

```dotenv
APP_ENV=dev
API_BASE=http://localhost:8000

# Gemini
GEMINI_API_KEY=xxx
GEMINI_MODEL=gemini-3-flash-preview

# Storage
SQLITE_PATH=/app/data/sqlite/app.db
KB_DIR=/app/data/kb
CHROMA_DIR=/app/data/chroma

# RAG Models
BGE_EMBED_MODEL=BAAI/bge-m3
BGE_RERANK_MODEL=BAAI/bge-reranker-base

# Web Search (optional)
SERPER_API_KEY=
TAVILY_API_KEY=
BRAVE_SEARCH_API_KEY=

# Langfuse (optional)
LANGFUSE_PUBLIC_KEY=
LANGFUSE_SECRET_KEY=
LANGFUSE_HOST=http://langfuse:3000
```

---

## 5. Docker（开发期最小可用）

### 5.1 `docker/docker-compose.yml`

```yaml
services:
  api:
    build:
      context: ..
      dockerfile: docker/Dockerfile
    env_file:
      - ../env/.env
    volumes:
      - ../data:/app/data
    ports:
      - "8000:8000"

  redis:
    image: redis:7
    ports:
      - "6379:6379"
    command: ["redis-server", "--appendonly", "yes"]
```

> 你后续如果想把多模型统一到 One-API / New-API，可另起一个服务容器；两者均是“统一格式调用并管理分发”的网关项目 ([GitHub][7])

---

## 6. 关键接口规范（给你的前端直接对接）

### 6.1 SSE 事件（建议统一）

* `message_delta`：assistant 增量文本
* `tool_call`：工具调用（name/args/call_id）
* `tool_result`：工具返回（call_id/result）
* `error`：错误
* `done`：结束

### 6.2 `/chat/stream` 请求体（示例）

```json
{
  "conversation_id": "uuid",
  "message": "用户输入",
  "attached_file_ids": ["file_id1", "file_id2"],
  "settings": {
    "temperature": 0.2,
    "max_steps": 6
  }
}
```

---

## 7. 核心代码骨架（能跑通的最小版本）

### 7.1 `src/app/core/sse.py`

```python
def sse(event: str, data: dict) -> str:
    # SSE 标准：每条消息以 \n\n 结束
    import json
    payload = json.dumps(data, ensure_ascii=False)
    return f"event: {event}\ndata: {payload}\n\n"
```

### 7.2 `src/app/llm/gemini_http.py`（直接走 REST + SSE）

Gemini 官方文档明确支持 `streamGenerateContent (SSE)` ([Google AI for Developers][8])

```python
from __future__ import annotations
import json
import httpx
from typing import AsyncIterator, Optional

class GeminiHTTPClient:
    def __init__(self, api_key: str, model: str):
        self.api_key = api_key
        self.model = model
        self.base = "https://generativelanguage.googleapis.com/v1beta"

    async def stream_text(self, prompt: str, system: Optional[str] = None) -> AsyncIterator[str]:
        url = f"{self.base}/models/{self.model}:streamGenerateContent?key={self.api_key}"
        body = {
            "contents": [
                {"role": "user", "parts": [{"text": prompt}]}
            ]
        }
        if system:
            body["systemInstruction"] = {"parts": [{"text": system}]}

        async with httpx.AsyncClient(timeout=None) as client:
            async with client.stream("POST", url, json=body) as r:
                r.raise_for_status()
                async for line in r.aiter_lines():
                    # SSE 形如：data: {...}
                    if not line.startswith("data:"):
                        continue
                    raw = line[len("data:"):].strip()
                    if raw == "[DONE]":
                        return
                    try:
                        obj = json.loads(raw)
                    except Exception:
                        continue
                    # 兼容取 text
                    for cand in obj.get("candidates", []):
                        content = cand.get("content", {})
                        for part in content.get("parts", []):
                            t = part.get("text")
                            if t:
                                yield t
```

### 7.3 Tool 抽象 + Registry（Skill + MCP）

```python
# src/app/tools/registry.py
from __future__ import annotations
from dataclasses import dataclass
from typing import Any, Callable, Dict, List

@dataclass
class Tool:
    name: str
    description: str
    input_schema: Dict[str, Any]
    invoke: Callable[[Dict[str, Any]], Any]

class ToolRegistry:
    def __init__(self):
        self._tools: Dict[str, Tool] = {}

    def register(self, tool: Tool) -> None:
        self._tools[tool.name] = tool

    def get(self, name: str) -> Tool:
        return self._tools[name]

    def list_tools(self) -> List[Tool]:
        return list(self._tools.values())
```

### 7.4 MCP Client 适配（占位即可，Day3 补全）

MCP 官方提供 Python SDK，并支持多种 transport ([modelcontextprotocol.github.io][12])

```python
# src/app/tools/mcp/client.py
from __future__ import annotations
from typing import Any, Dict, List

class MCPClient:
    """
    Day3: 用 mcp Python SDK 实现：
    - connect(server_config)
    - list_tools()
    - call_tool(name, args)
    """
    async def list_tools(self) -> List[Dict[str, Any]]:
        return []

    async def call_tool(self, name: str, args: Dict[str, Any]) -> Any:
        raise NotImplementedError
```

### 7.5 Agent 编排主逻辑（工具循环 + 事件流）

```python
# src/app/services/agent_service.py
from __future__ import annotations
import json
from typing import AsyncIterator, Dict, Any, Optional
from app.core.sse import sse
from app.llm.gemini_http import GeminiHTTPClient
from app.tools.registry import ToolRegistry

TOOL_PROTOCOL = """
你是一个工具增强型助手。你必须严格输出 JSON（单行）：
- 若需要调用工具：{"type":"tool_call","name":"<tool_name>","arguments":{...}}
- 若直接回答：{"type":"final","content":"..."}
不要输出多余文字。
"""

class AgentService:
    def __init__(self, llm: GeminiHTTPClient, tools: ToolRegistry):
        self.llm = llm
        self.tools = tools

    async def run_stream(
        self,
        user_message: str,
        context: str = "",
        max_steps: int = 6
    ) -> AsyncIterator[str]:
        working = f"{context}\n\n用户：{user_message}\n"
        for step in range(max_steps):
            # 先让模型“决定是否要用工具”（非流式也行；这里用简化：先流式收集到一个 JSON 行）
            buf = ""
            async for t in self.llm.stream_text(prompt=working, system=TOOL_PROTOCOL):
                buf += t
                # 简单策略：遇到换行就尝试 parse（你也可改为直到结束再 parse）
                if "\n" in buf:
                    break

            line = buf.strip().splitlines()[0]
            try:
                obj = json.loads(line)
            except Exception:
                # 解析失败：作为最终回答回退
                yield sse("message_delta", {"text": buf})
                yield sse("done", {})
                return

            if obj.get("type") == "final":
                content = obj.get("content", "")
                # 最终答案改为“真正流式输出”
                async for delta in self.llm.stream_text(prompt=f"{working}\n请用自然语言输出最终答案：{content}"):
                    yield sse("message_delta", {"text": delta})
                yield sse("done", {})
                return

            if obj.get("type") == "tool_call":
                name = obj["name"]
                args = obj.get("arguments", {})
                call_id = f"{step}-{name}"
                yield sse("tool_call", {"call_id": call_id, "name": name, "arguments": args})

                tool = self.tools.get(name)
                try:
                    result = tool.invoke(args)
                except Exception as e:
                    yield sse("tool_result", {"call_id": call_id, "error": str(e)})
                    working += f"\n工具 {name} 调用失败：{e}\n"
                    continue

                yield sse("tool_result", {"call_id": call_id, "result": result})
                working += f"\n工具 {name} 返回：{result}\n"
                continue

        yield sse("error", {"message": "Reached max_steps without final answer"})
        yield sse("done", {})
```

---

## 8. 联网搜索工具（你要的“再给两个”）

你原本写了 Serper/Google Search，这里补齐两个可用且 agent 生态成熟的：

* **Tavily Search API**（专为 agent/RAG 的实时搜索）([docs.tavily.com][13])
* **Brave Search API**（独立索引，支持 web/news/image/video 等）([Brave][14])

Serper 本身也可继续保留（低成本 Google SERP API）([serper.dev][4])

---

## 9. 你接下来最有效的执行顺序

1. 先把 **Day1 的 P0** 跑通：`/chat/stream` + Gemini streaming + SQLite messages
2. 再做 **Skill 工具**：先做 2 个（time、p2smi 或 mock）确保工具事件流 OK
3. Day2 上 RAG：KB 上传 + Chroma + BGE embedding + rerank
4. Day3 补 MCP：用 MCP Python SDK 接一个外部 server（哪怕是官方示例），再把你内部 SDK 包成 MCP server（下一阶段）

