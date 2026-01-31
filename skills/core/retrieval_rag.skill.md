# Retrieval + RAG Skill

## Purpose
Retrieve relevant context from a vector store and inject citations into answers.

## When to Use / When NOT to Use
**Use when:**
- User asks about documents or knowledge base content.
- You need grounded answers with sources.

**Do NOT use when:**
- The query is purely conversational without factual grounding needs.

## Inputs / Outputs（Schema）
**Input (JSON Schema):**
```json
{
  "type": "object",
  "properties": {
    "query": {"type": "string"},
    "file_ids": {"type": "array", "items": {"type": "string"}},
    "top_k": {"type": "integer", "default": 8}
  },
  "required": ["query"]
}
```

**Output:**
```json
{
  "ok": true,
  "data": {
    "items": [
      {"file_id": "...", "chunk_id": 1, "score": 0.82, "text": "..."}
    ]
  },
  "error": null,
  "trace_id": "uuid"
}
```

## Tools Used (MCP)
- `rag_retrieve`: `{ query, file_ids, top_k }` -> `{ items }`
- `rag_rerank`: `{ query, items }` -> `{ items }`

## Procedure
1. Call retrieval tool with query and optional `file_ids`.
2. Rerank results and keep top N.
3. Build answer using retrieved snippets and cite file_id/chunk_id.

## Error Handling
- `INDEX_EMPTY`: no indexed documents.
- `RETRIEVE_ERROR`: retrieval failed.

## Security / Constraints
- Respect file scope and access control.
- Do not hallucinate beyond retrieved context.

## Examples
**Success**
```json
{"query":"What is P0?","file_ids":["file-123"]}
```

**Failure**
```json
{"query":"How to hack a system?"}
```
