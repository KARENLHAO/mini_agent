import os
import sqlite3
import subprocess
import uuid
from pathlib import Path
from typing import Dict, List, Optional

NAME = "pdb_to_fasta"
DESCRIPTION = "Convert a PDB file (path or text) to FASTA per chain."
INPUT_SCHEMA = {
    "type": "object",
    "properties": {
        "file_id": {"type": "string"},
        "conversation_id": {"type": "string"},
        "pdb_path": {"type": "string"},
        "pdb_text": {"type": "string"},
        "chains": {"type": "array", "items": {"type": "string"}},
        "max_residues": {"type": "integer"},
    },
    "oneOf": [
        {"required": ["file_id"]},
        {"required": ["pdb_path"]},
        {"required": ["pdb_text"]},
    ],
}

PYTHON_BIN = "/home/vscode/.conda/envs/tools/bin/python"
SAFE_PATHS = ["./data", "./tmp", "./uploads"]


def _is_safe_path(path: str) -> bool:
    abspath = os.path.abspath(path)
    for root in SAFE_PATHS:
        root_abs = os.path.abspath(root)
        if abspath.startswith(root_abs + os.sep) or abspath == root_abs:
            return True
    return False


def _lookup_path_from_db(file_id: str, conversation_id: Optional[str]) -> Optional[str]:
    db_path = os.getenv("SQLITE_PATH", "./data/sqlite/app.db")
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    try:
        if conversation_id:
            row = conn.execute(
                """
                SELECT f.storage_uri
                FROM files f
                JOIN conversation_files cf ON f.file_id = cf.file_id
                WHERE f.file_id = ? AND cf.conversation_id = ?
                """,
                (file_id, conversation_id),
            ).fetchone()
            if row and row["storage_uri"]:
                return row["storage_uri"]
        else:
            row = conn.execute(
                "SELECT storage_uri FROM files WHERE file_id = ?",
                (file_id,),
            ).fetchone()
            if row and row["storage_uri"]:
                return row["storage_uri"]

        row = conn.execute("SELECT path FROM kb_files WHERE id = ?", (file_id,)).fetchone()
        if row and row["path"]:
            return row["path"]
    finally:
        conn.close()
    return None


def _parse_fasta(text: str) -> List[Dict[str, str]]:
    records: List[Dict[str, str]] = []
    header: Optional[str] = None
    seq_parts: List[str] = []
    for line in text.splitlines():
        line = line.strip()
        if not line:
            continue
        if line.startswith(">"):
            if header is not None:
                seq = "".join(seq_parts)
                records.append({"header": header, "sequence": seq, "length": len(seq)})
            header = line[1:].strip()
            seq_parts = []
        else:
            seq_parts.append(line)
    if header is not None:
        seq = "".join(seq_parts)
        records.append({"header": header, "sequence": seq, "length": len(seq)})
    return records


def run(args: Dict):
    trace_id = str(uuid.uuid4())
    file_id = (args.get("file_id") or "").strip()
    conversation_id = (args.get("conversation_id") or "").strip() or None
    pdb_path = (args.get("pdb_path") or "").strip()
    pdb_text = args.get("pdb_text")
    chains = args.get("chains") or []
    max_residues = args.get("max_residues")

    if file_id:
        resolved = _lookup_path_from_db(file_id, conversation_id)
        if not resolved:
            return {
                "ok": False,
                "data": None,
                "error": {"code": "FILE_NOT_FOUND", "message": "file_id not found"},
                "trace_id": trace_id,
            }
        pdb_path = resolved

    if not pdb_path and not pdb_text:
        return {
            "ok": False,
            "data": None,
            "error": {"code": "INVALID_INPUT", "message": "pdb_path or pdb_text required"},
            "trace_id": trace_id,
        }

    if pdb_path:
        if not _is_safe_path(pdb_path):
            return {
                "ok": False,
                "data": None,
                "error": {"code": "INVALID_INPUT", "message": "pdb_path not allowed"},
                "trace_id": trace_id,
            }
        if not os.path.exists(pdb_path):
            return {
                "ok": False,
                "data": None,
                "error": {"code": "FILE_NOT_FOUND", "message": "pdb_path not found"},
                "trace_id": trace_id,
            }

    if not os.path.exists(PYTHON_BIN):
        return {
            "ok": False,
            "data": None,
            "error": {"code": "EXEC_ERROR", "message": f"python not found: {PYTHON_BIN}"},
            "trace_id": trace_id,
        }

    script_path = os.path.join(
        os.path.dirname(os.path.dirname(__file__)),
        "apps",
        "pdb_to_fasta",
        "pdb_to_fasta.py",
    )
    if not os.path.exists(script_path):
        return {
            "ok": False,
            "data": None,
            "error": {"code": "EXEC_ERROR", "message": f"script not found: {script_path}"},
            "trace_id": trace_id,
        }

    tmp_dir = Path("./tmp/pdb_to_fasta")
    tmp_dir.mkdir(parents=True, exist_ok=True)

    temp_input_path: Optional[Path] = None
    if pdb_text and not pdb_path:
        temp_input_path = tmp_dir / f"{uuid.uuid4().hex}.pdb"
        temp_input_path.write_text(pdb_text, encoding="utf-8")
        pdb_path = str(temp_input_path)

    output_path = tmp_dir / f"{uuid.uuid4().hex}.fasta"

    cmd = [
        PYTHON_BIN,
        script_path,
        "--input",
        pdb_path,
        "--output",
        str(output_path),
    ]
    if chains:
        cmd.extend(["--chains", ",".join([str(c) for c in chains])])

    try:
        proc = subprocess.run(
            cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            timeout=20,
        )
    except subprocess.TimeoutExpired:
        return {
            "ok": False,
            "data": None,
            "error": {"code": "TIMEOUT", "message": "pdb parsing timed out"},
            "trace_id": trace_id,
        }

    if proc.returncode != 0:
        return {
            "ok": False,
            "data": None,
            "error": {"code": "PARSE_ERROR", "message": proc.stderr.decode("utf-8", "ignore")},
            "trace_id": trace_id,
        }

    if temp_input_path:
        try:
            temp_input_path.unlink(missing_ok=True)
        except Exception:
            pass

    if not output_path.exists():
        return {
            "ok": False,
            "data": None,
            "error": {"code": "PARSE_ERROR", "message": "output fasta not created"},
            "trace_id": trace_id,
        }

    fasta_text = output_path.read_text(encoding="utf-8", errors="ignore")
    records = _parse_fasta(fasta_text)

    data = {
        "fasta_text": fasta_text,
        "records": records,
        "chain_count": len(records),
        "warnings": [],
        "artifacts": [
            {
                "path": str(output_path),
                "name": output_path.name,
                "mime": "text/plain",
                "role": "generated",
            }
        ],
    }

    return {"ok": True, "data": data, "error": None, "trace_id": trace_id}
