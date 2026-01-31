# File Delivery Skill

## Purpose
Deliver tool-generated or uploaded files to the user with preview and download support.

## When to Use / When NOT to Use
**Use when:**
- A tool generates files that must be shown to the user.
- The user requests to download or preview artifacts.

**Do NOT use when:**
- Files are outside allowed storage paths.
- Content is unsafe or exceeds limits without a download pathway.

## Inputs / Outputs（Schema）
**Input (JSON Schema):**
```json
{
  "type": "object",
  "properties": {
    "conversation_id": {"type": "string"},
    "artifacts": {"type": "array", "items": {"type": "object"}}
  },
  "required": ["conversation_id", "artifacts"]
}
```

**Output:**
```json
{
  "ok": true,
  "data": {
    "attachments": [
      {
        "file_id": "file_x",
        "name": "a.fasta",
        "download_url": "/api/conversations/{cid}/files/{file_id}/download",
        "preview": {"status": "inline", "line_count": 42, "content": "..."}
      }
    ]
  },
  "error": null,
  "trace_id": "uuid"
}
```

## Tools Used (MCP)
- `read_text_preview`: `{ conversation_id, file_id }` -> `{ preview, download_url }`

## Procedure
1. Register generated files with the artifact registry to obtain `file_id` and `download_url`.
2. If preview is inline, render it; otherwise render stats + download button.
3. Do **not** return raw text when line_count > 50.

## Error Handling
- `INVALID_PATH`: file is outside allowed directory.
- `FILE_NOT_FOUND`: file missing.
- `PREVIEW_ERROR`: preview extraction failed.

## Security / Constraints
- Only allow files under `./data`, `./tmp`, or `./uploads`.
- Text preview is limited to **50 lines** and size caps.

## Examples
**Success**
```json
{"conversation_id":"c1","artifacts":[{"path":"./data/out/a.fasta","name":"a.fasta"}]}
```

**Failure**
```json
{"conversation_id":"c1","artifacts":[{"path":"/etc/passwd","name":"passwd"}]}
```
