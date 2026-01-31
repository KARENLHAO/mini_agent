# PDB to FASTA and Analyze Skill

## Purpose
Convert PDB structures to FASTA sequences and analyze them with an LLM via MCP tools.

## When to Use / When NOT to Use
**Use when:**
- User provides a PDB file/path and wants sequence-level analysis.
- You need chain-specific FASTA extraction.

**Do NOT use when:**
- The PDB file is outside allowed directories.
- File size exceeds limits or parsing times out.

## Inputs / Outputs（Schema）
**Input (JSON Schema):**
```json
{
  "type": "object",
  "properties": {
    "pdb_path": {"type": "string"},
    "pdb_text": {"type": "string"},
    "chains": {"type": "array", "items": {"type": "string"}},
    "max_residues": {"type": "integer"},
    "prompt_style": {"type": "string", "enum": ["brief", "normal"]}
  }
}
```

**Output:**
```json
{
  "ok": true,
  "data": {
    "fasta_by_chain": {"A": ">A\nMKT..."},
    "analysis": {"analysis_text": "...", "highlights": []},
    "ui_payload": {"sections": []}
  },
  "error": null,
  "trace_id": "uuid"
}
```

## Tools Used (MCP)
- `pdb_to_fasta`: `{ pdb_path | pdb_text, chains, max_residues }` -> `{ fasta_by_chain, stats, warnings }`
- `analyze_fasta_with_llm`: `{ fasta, prompt_style }` -> `{ analysis_text, highlights, detected_properties }`
- `pdb_to_fasta_and_analyze` (preferred): `{ pdb_path | pdb_text, chains, max_residues, prompt_style }` -> combined output

**MCP Call Example (preferred):**
```json
{
  "tool": "pdb_to_fasta_and_analyze",
  "arguments": {
    "pdb_path": "./data/pdbs/1abc.pdb",
    "prompt_style": "brief"
  }
}
```

**MCP Result Example:**
```json
{
  "ok": true,
  "data": {
    "fasta_by_chain": {"A": ">A\\nMKT..."},
    "analysis": {"analysis_text": "...", "highlights": []},
    "ui_payload": {"sections": []}
  },
  "error": null,
  "trace_id": "uuid"
}
```

## Procedure
1. Prefer calling `pdb_to_fasta_and_analyze` for a single-step flow.
2. If only PDB parsing is needed, call `pdb_to_fasta`.
3. If analysis is requested, call `analyze_fasta_with_llm` using FASTA output.
4. Return structured JSON and cite tool fields; do NOT invent sequences.

## Error Handling
- `INVALID_INPUT`: missing pdb_path/pdb_text or invalid chain.
- `FILE_NOT_FOUND`: path not found or outside allowlist.
- `PARSE_ERROR`: PDB parser failed.
- `LLM_ERROR`: analysis request failed.

## Security / Constraints
- Only allow `./data`, `./tmp`, uploads directories.
- File size <= 10MB; parsing timeout <= 10s.
- LLM timeout <= 30s.

## Examples
**Success**
```json
{
  "pdb_path": "./data/pdbs/1abc.pdb",
  "prompt_style": "brief"
}
```

**Failure**
```json
{
  "pdb_path": "/etc/passwd"
}
```
