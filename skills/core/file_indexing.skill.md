# File Indexing Skill

## Purpose
Index files per conversation and keep them queryable across restarts.

## When to Use / When NOT to Use
**Use when:**
- A tool or user upload produces a file that should be attached to a conversation.
- You need file lists for UI rendering.

**Do NOT use when:**
- File paths are outside allowlisted storage.
- The file is too large or binary for inline preview.

## Inputs / Outputs（Schema）
**Input (JSON Schema):**
```json
{
  "type": "object",
  "properties": {
    "conversation_id": {"type": "string"},
    "file_id": {"type": "string"},
    "name": {"type": "string"},
    "mime": {"type": "string"},
    "size_bytes": {"type": "integer"},
    "preview_status": {"type": "string"}
  },
  "required": ["conversation_id", "file_id", "name"]
}
```

**Output:**
```json
{
  "ok": true,
  "data": {
    "indexed": true,
    "download_url": "/api/conversations/{cid}/files/{file_id}/download"
  },
  "error": null,
  "trace_id": "uuid"
}
```

## Tools Used (MCP)
- `read_text_preview` for later access to inline previews.

## Procedure
1. Store file metadata in the `files` table.
2. Link file to conversation in `conversation_files`.
3. Attach to message in `message_attachments`.
4. Extract preview if text and within limits.

## Error Handling
- `INVALID_INPUT`: missing identifiers.
- `FILE_NOT_FOUND`: storage missing.

## Security / Constraints
- Enforce allowlist and size caps.
- Inline preview only if `<= 50` lines.

## Examples
**Success**
```json
{"conversation_id":"c1","file_id":"file_x","name":"a.txt","preview_status":"inline"}
```

**Failure**
```json
{"conversation_id":"c1","file_id":"file_x","name":"a.bin","preview_status":"binary"}
```
