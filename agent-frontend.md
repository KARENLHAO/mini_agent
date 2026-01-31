## 1. 目标与对齐点

### 1.1 体验目标（“高度相似”的关键构件）

* **三段式布局**：左侧会话栏 + 主聊天区 +（可选）右侧抽屉
* **消息线程**：用户/助手消息分层展示，assistant 支持**流式增量追加**
* **输入区**：多行输入、Enter 发送 / Shift+Enter 换行、发送中支持“停止生成”
* **工具可视化**：把后端 SSE 的 `tool_call` / `tool_result` 作为可折叠卡片插入消息流
* **知识库/附件绑定**：会话级“已绑定文件”可视化（chips），并随 `/chat/stream` 请求发送 `attached_file_ids`
* **设置面板**：API Base、模型参数（temperature / max_steps）、系统提示（可选）
* **稳健性**：断线提示、自动重连策略、请求超时、错误 toast

---

## 2. 技术栈（TypeScript + React）

### 2.1 核心

* React 18 + TypeScript
* Vite（构建与本地开发）
* Zustand（会话、消息、上传、设置等全局状态）
* CSS Modules + CSS Variables（深浅色主题、组件隔离）

### 2.2 渲染与交互

* Markdown：`react-markdown` + `remark-gfm`
* 代码高亮：`rehype-highlight` 或 `prism-react-renderer`
* SSE/Stream：

  * 推荐：`fetch` + `ReadableStream`（兼容性好、便于自定义解析）
  * 备选：原生 `EventSource`（但 POST SSE 需变通；你的后端是 POST /chat/stream，通常更适合 fetch stream）

### 2.3 工程工具

* ESLint + Prettier
* Vitest + React Testing Library（可选，2–3 天周期可暂缓）

---

## 3. 与后端的契约（前端需要严格遵守）

### 3.1 后端接口（你方案中的建议）

* `GET /health`
* `GET /conversations`
* `POST /conversations`
* `PATCH /conversations/{id}`
* `DELETE /conversations/{id}`
* `POST /kb/files`（multipart）
* `GET /kb/files`
* `POST /chat/stream`（SSE/stream）

### 3.2 `/chat/stream` 请求体（前端发送）

```json
{
  "conversation_id": "uuid",
  "message": "用户输入",
  "attached_file_ids": ["file_id1", "file_id2"],
  "settings": { "temperature": 0.2, "max_steps": 6 }
}
```

### 3.3 SSE 事件（前端解析并落入消息流）

后端事件格式（你后端 `sse(event, data)`）：

* `message_delta`: `{ "text": "..." }`
* `tool_call`: `{ "call_id": "...", "name": "...", "arguments": {...} }`
* `tool_result`: `{ "call_id": "...", "result": ... }` 或 `{ "call_id": "...", "error": "..." }`
* `error`: `{ "message": "..." }`
* `done`: `{}`

前端要保证：

* `message_delta` 只追加到“当前生成中的 assistant 消息”
* `tool_call/tool_result` 插入为独立的“事件卡片”，并可折叠显示
* `done` 时结束 streaming 状态、恢复输入区

---

## 4. 信息架构与组件设计（ChatGPT 相似）

### 4.1 页面层级

* `AppShell`

  * `Sidebar`：会话列表（搜索/新建/重命名/删除）
  * `ChatPane`

    * `Topbar`：当前会话标题、状态、设置入口
    * `MessageList`：消息线程（含工具卡片）
    * `Composer`：输入 + 附件 + 发送/停止
  * `SettingsDrawer`（可选右侧抽屉）

### 4.2 关键交互（必须实现）

* 自动滚动：生成中默认“贴底”，用户滚动上去后不强制拉回；出现“回到底部”按钮
* 输入快捷键：Enter 发送、Shift+Enter 换行；发送中 Enter 禁用
* Stop：中断前端流（AbortController），并将 UI 状态恢复
* 错误：toast + 消息流插入 error 卡片（便于追溯）

---

## 5. 目录结构（Tree）

该结构强调“按领域 feature 切分”，并把“协议层（SSE parser、API client）”抽离出来，便于后续扩展 MCP/Skill 更多事件类型。

```text
mini-agent-web/
├─ public/
│  └─ favicon.ico
├─ src/
│  ├─ app/
│  │  ├─ App.tsx                       # AppShell：Sidebar + ChatPane + Drawer
│  │  ├─ providers/
│  │  │  ├─ ThemeProvider.tsx          # 深浅色主题（CSS variables）
│  │  │  └─ ToastProvider.tsx          # 全局通知
│  │  └─ bootstrap.ts                  # 应用初始化（加载设置、拉取会话列表）
│  ├─ components/
│  │  ├─ layout/
│  │  │  ├─ Sidebar/
│  │  │  │  ├─ Sidebar.tsx
│  │  │  │  ├─ ConversationList.tsx
│  │  │  │  ├─ ConversationItem.tsx
│  │  │  │  └─ Sidebar.module.css
│  │  │  ├─ Topbar/
│  │  │  │  ├─ Topbar.tsx
│  │  │  │  └─ Topbar.module.css
│  │  │  └─ SplitView.module.css
│  │  ├─ chat/
│  │  │  ├─ MessageList.tsx            # 滚动锚点、虚拟化（可后续加）
│  │  │  ├─ MessageItem.tsx            # role: user/assistant/system
│  │  │  ├─ ToolEventItem.tsx          # tool_call/tool_result 卡片
│  │  │  ├─ MarkdownView.tsx           # Markdown + code highlight + copy
│  │  │  └─ chat.module.css
│  │  ├─ composer/
│  │  │  ├─ Composer.tsx               # 输入区 + 发送/停止
│  │  │  ├─ AttachmentBar.tsx          # 已绑定文件 chips
│  │  │  ├─ FilePicker.tsx             # 上传 md/txt
│  │  │  └─ composer.module.css
│  │  └─ common/
│  │     ├─ Button.tsx
│  │     ├─ Icon.tsx
│  │     ├─ Modal.tsx
│  │     ├─ Spinner.tsx
│  │     └─ Skeleton.tsx
│  ├─ features/
│  │  ├─ conversations/
│  │  │  ├─ convoStore.ts              # Zustand：会话列表、当前会话
│  │  │  └─ convoApi.ts                # /conversations CRUD
│  │  ├─ chat/
│  │  │  ├─ chatStore.ts               # Zustand：消息、streaming 状态、abort
│  │  │  ├─ chatApi.ts                 # /chat/stream 请求封装
│  │  │  ├─ stream/
│  │  │  │  ├─ sseParser.ts            # 解析 event/data -> StreamEvent
│  │  │  │  └─ streamClient.ts         # fetch ReadableStream + AbortController
│  │  │  └─ reducers.ts                # message_delta/tool_call/tool_result 的状态更新策略
│  │  ├─ kb/
│  │  │  ├─ kbStore.ts                 # 已上传文件列表、选中绑定
│  │  │  └─ kbApi.ts                   # /kb/files upload/list
│  │  └─ settings/
│  │     ├─ settingsStore.ts           # API_BASE、temperature、max_steps、system prompt
│  │     └─ SettingsDrawer.tsx
│  ├─ hooks/
│  │  ├─ useAutoScroll.ts              # ChatGPT 式滚动策略
│  │  ├─ useHotkeys.ts                 # Enter/Shift+Enter
│  │  └─ useDebounce.ts
│  ├─ services/
│  │  ├─ http.ts                       # fetch 封装、错误规范化
│  │  └─ endpoints.ts                  # API base + 路径常量
│  ├─ types/
│  │  ├─ api.ts                        # Conversation, KBFile, ChatRequest
│  │  ├─ chat.ts                       # Message, ToolEvent, StreamEvent
│  │  └─ index.ts
│  ├─ styles/
│  │  ├─ globals.css                   # reset、字体、滚动条
│  │  ├─ theme.css                     # CSS variables（light/dark）
│  │  └─ markdown.css                  # Markdown 排版
│  ├─ main.tsx
│  └─ vite-env.d.ts
├─ .env.example                        # VITE_API_BASE
├─ index.html
├─ package.json
├─ tsconfig.json
└─ vite.config.ts
```

---

## 6. 状态模型（前端必须“以流为核心”）

### 6.1 Message 与 ToolEvent（建议类型）

* `ChatMessage`

  * `id: string`
  * `conversationId: string`
  * `role: 'user' | 'assistant' | 'system'`
  * `content: string`
  * `createdAt: number`
* `ToolEvent`

  * `id: string`
  * `conversationId: string`
  * `kind: 'tool_call' | 'tool_result' | 'error'`
  * `callId?: string`
  * `name?: string`
  * `arguments?: unknown`
  * `result?: unknown`
  * `error?: string`
  * `createdAt: number`

在 UI 里，`MessageList` 渲染的是 **统一的 timeline items**：

* `type: 'message' | 'tool'`
* `payload: ChatMessage | ToolEvent`

### 6.2 Streaming 状态（chatStore）

* `isStreaming: boolean`
* `activeAssistantMessageId?: string`
* `abortController?: AbortController`
* `userAtBottom: boolean`（useAutoScroll 控制）

---

## 7. SSE/Stream 客户端设计（适配你的 POST /chat/stream）

### 7.1 为什么选 fetch + ReadableStream

你的后端是 `POST /chat/stream`，而 `EventSource` 原生只支持 GET；可以绕，但不值得。推荐：

* `fetch(url, { method: 'POST', body, signal })`
* `response.body.getReader()` 逐段读
* `sseParser` 把 `event:` 与 `data:` 解析成 `{event, data}`

### 7.2 解析策略（必须健壮）

* 支持 data 分多行
* 支持 chunk 边界切割（半行）
* 遇到 `done` 释放 streaming
* 遇到 `error` 插入 ToolEventItem，并停止流

---

## 8. UI/样式规范（保持“观感相似”但不复制品牌）

### 8.1 视觉原则

* 布局密度中等偏松（消息最大宽度 720–840px）
* 边框 + 轻阴影 + 圆角 12–16px
* 用户/助手气泡弱区分（背景色/边框不同）
* 工具卡片：更像系统事件（灰底、可折叠、参数/结果用等宽字体）

### 8.2 主题

`styles/theme.css` 定义变量：

* `--bg`, `--panel`, `--text`, `--muted`
* `--border`, `--shadow`
* `--primary`, `--danger`
* `--code-bg`, `--code-border`

---

## 9. 环境配置与运行方式

### 9.1 `.env.example`

```dotenv
VITE_API_BASE=http://localhost:8000
VITE_APP_NAME=Mini Agent
```

### 9.2 Scripts（package.json 期望）

* `dev`：Vite 开发
* `build`：产物构建
* `preview`：本地预览

---

## 10. 验收标准（与后端联调）

### 10.1 必须通过（P0）

* 打开页面能加载会话列表（或创建默认会话）
* 发送消息后，assistant **流式增量显示**
* `Stop` 可中断生成（UI 恢复可继续发）

### 10.2 建议通过（P1）

* 上传 md/txt 后可看到 KB 文件列表
* 选中文件后，在 AttachmentBar 显示 chips，并在请求中携带 `attached_file_ids`
* SSE 收到 `tool_call/tool_result` 能以卡片展示并可折叠

### 10.3 稳健性（P2）

* 后端断开/报错：前端提示明确且不崩溃
* 自动滚动逻辑符合预期（上滚不强制拉回）

---

## 11. 你落地时的推荐实现顺序（对应 2–3 天节奏）

1. **Day1**：AppShell + Sidebar（会话）+ MessageList + Composer（本地假数据）
2. **Day1 晚**：接 `/conversations` + `/chat/stream`，跑通 `message_delta/done`
3. **Day2**：接 `/kb/files` upload/list + AttachmentBar，确保请求携带 file_ids
4. **Day2 晚**：接 `tool_call/tool_result` UI 卡片与事件插入
5. **Day3**：SettingsDrawer + 错误/重连 + 细节打磨（scroll、copy code、toast）
