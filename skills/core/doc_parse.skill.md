# Document Parsing Skill

## Purpose
Parse PDF/DOCX/MD into clean text chunks for downstream retrieval or analysis.

## When to Use / When NOT to Use
**Use when:**
- You need structured text from a document.
- You are preparing content for RAG indexing.

**Do NOT use when:**
- The file type is unsupported or binary.
- The file is outside allowed directories.

## Inputs / Outputs（Schema）
**Input (JSON Schema):**
```json
{
  "type": "object",
  "properties": {
    "path": {"type": "string"},
    "format": {"type": "string", "enum": ["pdf", "docx", "md", "txt"]}
  },
  "required": ["path"]
}
```

**Output:**
```json
{
  "ok": true,
  "data": {"text": "...", "pages": 12},
  "error": null,
  "trace_id": "uuid"
}
```

## Tools Used (MCP)
- `doc_parse` (if available): `{ path, format }` -> `{ text, pages }`

## Procedure
1. Validate input path and size.
2. Determine parser based on file extension.
3. Extract text and normalize whitespace.
4. Return structured JSON with metadata.

## Error Handling
- `INVALID_INPUT`: missing path or unsupported format.
- `PARSE_ERROR`: parser failed.

## Security / Constraints
- Respect path allowlist.
- Max file size and parse timeout.

## Examples
**Success**
```json
{"path":"./data/kb/report.pdf","format":"pdf"}
```

**Failure**
```json
{"path":"./data/kb/report.exe"}
```
