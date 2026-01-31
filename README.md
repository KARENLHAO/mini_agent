# Mini Agent Workspace

本仓库包含前端、后端、热插拔 skills（Markdown）与 tools（Python）的完整工程化实现。

## 目录说明

- `mini-agent-backend/`：FastAPI 后端（SSE、RAG、MCP 工具、文件索引/下载）
- `mini-agent-web/`：React 前端
- `skills/`：技能文档（`*.skill.md`，供 LLM 检索/注入）
- `tools/`：本地热插拔工具（Python 脚本）
- `mcp_server/`：独立 MCP tools server（可选）

---

## 环境准备

### Python（后端）
```bash
conda env create -f ./environment.yml
conda activate mini-agent
```

### Node（前端）
```bash
cd mini-agent-web
pnpm i
```

---

## 启动服务

**后端**
```bash
./run_backend.sh
```

**前端**
```bash
./run_frontend.sh
```

然后在浏览器打开前端地址（VSCode Ports 转发后的 URL 或终端提示的地址）。

---

##  Skills（Markdown）

**位置：** `./skills/**/**/*.skill.md`

**新增步骤：**
1. 在 `skills/` 下创建新文件（例如 `skills/core/my_skill.skill.md`）。
2. 按固定章节编写：`Purpose`, `When to Use / When NOT to Use`, `Inputs / Outputs（Schema）`, `Tools Used (MCP)`, `Procedure`, `Error Handling`, `Security / Constraints`, `Examples`。
3. 保存即可生效，后端会自动扫描并匹配相关 skill。

---

##  Tools（Python）

**位置：** `./tools/*.py`

后端每次请求都会检测 `tools` 目录的文件变更并自动重载。

### 方式 A（推荐）：`TOOL` dict
```python
# tools/hello.py
def run(args: dict):
    return {"message": f"hello {args.get('name','world')}"}

TOOL = {
    "name": "hello",
    "description": "Say hello",
    "input_schema": {"type": "object", "properties": {"name": {"type": "string"}}},
    "invoke": run
}
```

### 方式 B：`NAME` + `run`
```python
NAME = "echo"
DESCRIPTION = "Echo input"
INPUT_SCHEMA = {"type": "object", "properties": {"text": {"type": "string"}}}

def run(args: dict):
    return {"text": args.get("text","")}
```

### 方式 C：`get_tool()`
```python
from app.mcp_server.registry import Tool

def get_tool():
    return Tool(
        name="custom",
        description="Custom tool",
        input_schema={"type": "object"},
        invoke=lambda args: {"ok": True},
    )
```

---

## 文件索引与下载（Artifacts）

工具生成文件后，将 `artifacts` 返回给后端，系统会自动注册为对话附件：

```json
{
  "ok": true,
  "data": {
    "artifacts": [
      {"path":"./tmp/a.fasta","name":"a.fasta","mime":"text/plain"}
    ]
  }
}
```

后端自动返回 `attachments`，包含 `download_url` 与 `preview`。

### 存储路径
```
./data/artifacts/u_{user_id}/c_{conversation_id}/f_{file_id}/{filename}
```

### 接口
- `GET /api/conversations/{conversation_id}/files`
- `GET /api/conversations/{conversation_id}/files/{file_id}/download`
- `GET /api/conversations/{conversation_id}/files/{file_id}/preview`

### Preview 规则
- 仅当文本行数 **≤ 50** 且小于阈值时返回原文；
- 超过 50 行或过大：只返回统计信息 + 下载链接。

---

## 前端交互测试（面向用户）

1. 打开前端页面，确认会话列表可加载。
2. 发送消息，确认 **assistant 流式输出**。
3. 上传 `.md/.txt` 文件，绑定会话后提问，确认 RAG 生效。
4. 触发生成文件的工具，确认前端出现文件卡片与下载按钮。
5. 文件 ≤50 行应出现 inline preview；>50 行只显示统计信息。
6. 重启后端后，文件仍可索引与下载。

---

## 配置

后端 `.env` 建议：
```
SKILLS_DIR=../skills
TOOLS_DIR=../tools
```

其他参数见 `mini-agent-backend/env/.env.example`。
