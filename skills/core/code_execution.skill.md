# Code Execution Skill

## Purpose
Safely execute code or commands in a sandboxed environment with strict limits.

## When to Use / When NOT to Use
**Use when:**
- You must run small scripts or calculations.
- You need reproducible outputs (e.g., tests, formatting).

**Do NOT use when:**
- The code accesses network or system paths outside the allowlist.
- The task is dangerous (data exfiltration, destructive operations).

## Inputs / Outputs（Schema）
**Input (JSON Schema):**
```json
{
  "type": "object",
  "properties": {
    "language": {"type": "string", "enum": ["python", "bash"]},
    "code": {"type": "string"},
    "timeout_sec": {"type": "integer", "default": 10}
  },
  "required": ["language", "code"]
}
```

**Output:**
```json
{
  "ok": true,
  "data": {"stdout": "...", "stderr": "...", "exit_code": 0},
  "error": null,
  "trace_id": "uuid"
}
```

## Tools Used (MCP)
- `code_exec`: `{ language, code, timeout_sec }` -> `{ stdout, stderr, exit_code }`

## Procedure
1. Validate language and code size.
2. Run in a sandbox with a timeout.
3. Return structured output.

## Error Handling
- `TIMEOUT`: execution exceeded limit.
- `INVALID_INPUT`: bad language or empty code.

## Security / Constraints
- No network access.
- No file system writes outside allowlist.
- Max runtime 10s.

## Examples
**Success**
```json
{"language":"python","code":"print(1+1)"}
```

**Failure**
```json
{"language":"bash","code":"rm -rf /"}
```
