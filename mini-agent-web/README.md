# Mini Agent Web

React 18 + TypeScript + Vite + Zustand front-end for the mini-agent backend.

## Start

```bash
pnpm i
pnpm dev
```

Create `.env` based on `.env.example` if you need to override the API base.

```bash
cp .env.example .env
```

## Backend Contract

The UI expects these endpoints:

- `GET /health`
- `GET /conversations`
- `POST /conversations`
- `PATCH /conversations/{id}`
- `DELETE /conversations/{id}`
- `POST /kb/files`
- `GET /kb/files`
- `POST /chat/stream` (SSE stream)

`/chat/stream` request payload:

```json
{
  "conversation_id": "uuid",
  "message": "用户输入",
  "attached_file_ids": ["file_id1"],
  "settings": { "temperature": 0.2, "max_steps": 6 }
}
```

SSE events: `message_delta`, `tool_call`, `tool_result`, `error`, `done`.

## Notes

- `Settings` drawer lets you change `API Base`, `temperature`, `max_steps`.
- Attachments are per-conversation and sent as `attached_file_ids`.
