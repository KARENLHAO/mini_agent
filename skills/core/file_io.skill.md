# File IO Skill

## Purpose
Safely read/write files for downstream tools (parsing, RAG, analysis) while enforcing path and size constraints.

## When to Use / When NOT to Use
**Use when:**
- You need to read a local file for parsing or indexing.
- You need to save output artifacts to an approved directory.

**Do NOT use when:**
- The file path is outside the allowlist.
- The file is too large or binary when only text is supported.

## Inputs / Outputs（Schema）
**Input (JSON Schema):**
```json
{
  "type": "object",
  "properties": {
    "path": {"type": "string", "description": "Local file path"},
    "mode": {"type": "string", "enum": ["read", "write"]},
    "content": {"type": "string", "description": "Required for write"}
  },
  "required": ["path", "mode"]
}
```

**Output:**
```json
{
  "ok": true,
  "data": {"content": "..."},
  "error": null,
  "trace_id": "uuid"
}
```

## Tools Used (MCP)
- `file_read` (if available): `{ path }` -> `{ content }`
- `file_write` (if available): `{ path, content }` -> `{ bytes_written }`

## Procedure
1. Validate `path` against allowlisted roots (e.g., `./data`, `./tmp`, uploads).
2. Reject if file size exceeds limits (e.g., 10MB).
3. If `mode=read`, call `file_read` tool; if `mode=write`, call `file_write`.
4. Return structured JSON.

## Error Handling
- `FILE_NOT_FOUND`: file does not exist.
- `INVALID_PATH`: path is outside allowlist.
- `FILE_TOO_LARGE`: size exceeds limit.

## Security / Constraints
- Only allowlisted directories are accessible.
- Enforce size limits.
- Do not read hidden/system files.

## Examples
**Success**
```json
{"path":"./data/kb/notes.md","mode":"read"}
```

**Failure**
```json
{"path":"/etc/passwd","mode":"read"}
```
