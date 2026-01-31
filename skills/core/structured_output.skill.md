# Structured Output Skill

## Purpose
Ensure model outputs stable JSON that is schema-valid and easy for UI consumption.

## When to Use / When NOT to Use
**Use when:**
- The UI expects structured fields.
- Tools return structured data that must be passed through.

**Do NOT use when:**
- Free-form narrative is explicitly requested without structure.

## Inputs / Outputs（Schema）
**Input (JSON Schema):**
```json
{
  "type": "object",
  "properties": {
    "schema": {"type": "object"},
    "content": {"type": "string"}
  },
  "required": ["schema", "content"]
}
```

**Output:**
```json
{
  "ok": true,
  "data": {"valid": true, "json": {"...": "..."}},
  "error": null,
  "trace_id": "uuid"
}
```

## Tools Used (MCP)
- `json_validate`: `{ schema, content }` -> `{ valid, errors }`

## Procedure
1. Build a JSON-only response.
2. Validate against schema.
3. If invalid, repair and re-validate.

## Error Handling
- `VALIDATION_ERROR`: schema mismatch.

## Security / Constraints
- Output must be JSON only (single object).

## Examples
**Success**
```json
{"schema":{"type":"object","properties":{"x":{"type":"number"}}},"content":"{\"x\":1}"}
```

**Failure**
```json
{"schema":{"type":"object"},"content":"not json"}
```
