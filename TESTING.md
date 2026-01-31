
# 项目端到端测试指南

本文档描述了用于验证本仓库所有主要功能的**手动、面向用户的测试**流程。

---

## 0）前置条件

1. 激活 Python 环境并安装后端依赖：

```bash
conda env create -f ./environment.yml
conda activate mini-agent
```

2. 安装前端依赖：

```bash
cd mini-agent-web
pnpm i
```

3. 配置后端环境变量：

```bash
cp mini-agent-backend/env/.env.example mini-agent-backend/env/.env
# 编辑 env/.env，填入你的 keys
```

---

## 1）启动服务

**后端**

```bash
./run_backend.sh
```

**前端**

```bash
./run_frontend.sh
```

打开前端 URL（通过 VSCode 端口转发或终端输出获取）。

---

## 2）基础聊天 + SSE 流式输出

1. 打开聊天 UI。
2. 新建一个会话（conversation）。
3. 发送一条消息。
4. 验证：

   * 助手回复以分块形式流式输出（`message_delta`）。
   * 点击“Stop”可以中断生成，并且 UI 能恢复正常可用。

---

## 3）会话持久化

1. 新建一个会话并发送 2–3 条消息。
2. 停止后端并重新启动。
3. 刷新前端页面。
4. 验证旧会话仍然存在，并且可以继续对话。

---

## 4）Skills 自动匹配

1. 在 `skills/` 目录下新增一个 skill 文档（例如：`skills/core/demo.skill.md`）。
2. 发送一条内容与该文件名及用途明显匹配的消息。
3. 验证 LLM 的行为符合该 skill 文档的指令。

---

## 5）工具热插拔（本地工具）

1. 在 `tools/` 下新增一个工具脚本（例如 `tools/hello.py`）。
2. 发送一条应触发该工具调用的提示语。
3. 验证在时间线中出现 `tool_call` → `tool_result`。

示例工具：

```python
def run(args: dict):
    return {"message": f"hello {args.get('name','world')}"}

TOOL = {
  "name": "hello",
  "description": "Say hello",
  "input_schema": {"type": "object", "properties": {"name": {"type": "string"}}},
  "invoke": run
}
```

---

## 6）知识库上传 + RAG

1. 在 UI 中上传一个 `.md` 或 `.txt` 文件。
2. 将该文件绑定到当前会话。
3. 提问一个只能从该文档中才能回答的问题。
4. 验证回答引用了检索到的内容。

---

## 7）文件产物（生成文件）

### 7.1 行内预览（<=50 行）

1. 使用一个工具输出 `artifacts`，其中包含一个较小的文本文件。
2. 验证页面出现文件卡片，并提供行内预览。

### 7.2 内容过长（>50 行）

1. 生成一个超过 50 行的文本文件。
2. 验证预览只显示**状态信息**，不展示原始内容，但仍可下载。

---

## 8）文件列表 + 下载

1. 打开某个会话的文件列表接口（`GET /api/conversations/{cid}/files`）。
2. 使用 `download_url` 下载文件。
3. 验证下载到的文件内容与生成输出一致。

---

## 9）`read_text_preview` 工具

1. 让助手调用 `read_text_preview`，并传入 `conversation_id` 和 `file_id`。
2. 验证：

   * 如果可预览，则返回行内预览内容。
   * 否则返回状态信息 + `download_url`。

---

## 10）重启与重新索引

1. 停止后端。
2. 再次启动后端。
3. 验证：

   * 会话文件列表仍然可用。
   * 下载仍然可用。
   * 预览规则与之前一致。

---

## 11）失败场景

1. 提供一个工具产物，其路径在允许列表之外（例如 `/etc/passwd`）。
2. 验证注册失败，并且不会返回任何附件。

---

## 12）可选：MCP 工具服务器

如果你运行独立 MCP 服务器（`mcp_server/`）：

1. 启动它：

```bash
cd mcp_server
pip install -e .[dev]
python -m mcp_server.server
```

2. 配置后端的 `MCP_SERVERS` 进行连接。
3. 调用 MCP 工具；验证它出现在工具列表中且可以被调用。

---

## 期望结果汇总

* 流式输出正常
* 会话可持久化
* Skills 能正确匹配
* 工具可以动态热插拔
* KB / RAG 正常
* 文件产物可索引、可预览、可下载
* 预览规则生效（<=50 行）
* 重启不会破坏文件索引

---
