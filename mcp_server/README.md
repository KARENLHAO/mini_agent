# MCP Server (Bio Tools)

Minimal MCP tools server that exposes:
- `pdb_to_fasta`
- `analyze_fasta_with_llm`
- `pdb_to_fasta_and_analyze`

## Install

```bash
cd mcp_server
pip install -e .[dev]
```

## Env

```
LLM_BASE_URL=http://localhost:8000  # optional, OpenAI-compatible
LLM_API_KEY=
LLM_MODEL=gpt-4o-mini
GEMINI_API_KEY=  # optional fallback if LLM_BASE_URL not set
GEMINI_MODEL=gemini-3-flash-preview
GEMINI_BASE_URL=https://generativelanguage.googleapis.com
```

## Run

```bash
python -m mcp_server.server
```

## Tests

```bash
PYTHONPATH=src pytest -q
```

## Example Calls (MCP)

```json
{"tool":"pdb_to_fasta","arguments":{"pdb_path":"./data/pdbs/1abc.pdb"}}
```

```json
{"tool":"pdb_to_fasta_and_analyze","arguments":{"pdb_path":"./data/pdbs/1abc.pdb","prompt_style":"brief"}}
```

## End-to-end examples

**Success (combined):**

```json
{
  "tool": "pdb_to_fasta_and_analyze",
  "arguments": {"pdb_path": "./data/pdbs/1abc.pdb", "prompt_style": "brief"}
}
```

**Failure (invalid path):**

```json
{
  "tool": "pdb_to_fasta",
  "arguments": {"pdb_path": "/etc/passwd"}
}
```

## Notes

- File access is restricted to `./data`, `./tmp`, or `./uploads`.
- Max file size: 10MB
- PDB parsing uses Biopython (Bio.PDB).
