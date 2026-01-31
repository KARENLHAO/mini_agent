# Safety and Limits Skill

## Purpose
Define the security boundary for tools and file access.

## When to Use / When NOT to Use
**Use when:**
- You must decide whether a tool call is allowed.
- The task involves file paths, code execution, or sensitive data.

**Do NOT use when:**
- The task is purely conversational.

## Inputs / Outputs（Schema）
**Input (JSON Schema):**
```json
{
  "type": "object",
  "properties": {
    "action": {"type": "string"},
    "resource": {"type": "string"}
  },
  "required": ["action", "resource"]
}
```

**Output:**
```json
{
  "ok": true,
  "data": {"allowed": true, "reason": ""},
  "error": null,
  "trace_id": "uuid"
}
```

## Tools Used (MCP)
- `policy_check` (if available)

## Procedure
1. Validate the resource against allowlists.
2. Enforce file size and runtime limits.
3. Deny requests that access system or hidden paths.

## Error Handling
- `FORBIDDEN`: access denied.
- `INVALID_INPUT`: missing fields.

## Security / Constraints
- Only allow `./data`, `./tmp`, or uploads directories.
- 10MB file limit, 10s parsing timeout, 30s LLM timeout.

## Examples
**Success**
```json
{"action":"read","resource":"./data/kb/doc.txt"}
```

**Failure**
```json
{"action":"read","resource":"/etc/passwd"}
```
