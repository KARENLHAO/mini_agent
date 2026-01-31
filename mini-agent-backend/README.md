# Mini Agent Backend

FastAPI backend with persistent memory, RAG (Chroma + BGE), tool loop (Skill + MCP), and SSE streaming.

## Start

```bash
conda activate mini-agent
cd mini-agent-backend
export PYTHONPATH=./src
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Environment:

```bash
cp env/.env.example env/.env
# edit env/.env
```

## Endpoints

- `GET /health`
- `GET /conversations`
- `POST /conversations`
- `PATCH /conversations/{id}`
- `DELETE /conversations/{id}`
- `POST /kb/files`
- `GET /kb/files`
- `POST /chat/stream` (SSE)
- `GET /api/conversations/{conversation_id}/files`
- `GET /api/conversations/{conversation_id}/files/{file_id}/download`
- `GET /api/conversations/{conversation_id}/files/{file_id}/preview`

## SSE Contract

`/chat/stream` returns events:

- `message_delta`: `{ "text": "..." }`
- `tool_call`: `{ "call_id": "...", "name": "...", "arguments": {...} }`
- `tool_result`: `{ "call_id": "...", "result": ... }` or `{ "call_id": "...", "error": "..." }`
- `error`: `{ "message": "..." }`
- `done`: `{}`

## KB Upload & Retrieval

Upload a markdown/text file:

```bash
curl -F "file=@./notes.md" http://localhost:8000/kb/files
```

List files:

```bash
curl http://localhost:8000/kb/files
```

## SSE Test

```bash
curl -N http://localhost:8000/chat/stream \
  -H "Content-Type: application/json" \
  -d '{
    "conversation_id":"test-123",
    "message":"现在是什么时间？",
    "attached_file_ids":[],
    "settings":{"temperature":0.2,"max_steps":6}
  }'
```

## File Attachments

Tools can return `artifacts` (list of `{path,name,mime,role}`) and the backend will register them into the file index, returning `attachments` with download URLs and inline previews (<=50 lines).

## Persistence

SQLite, KB files, and Chroma are stored under `./data` (default). Restarting the backend preserves conversations and messages.
