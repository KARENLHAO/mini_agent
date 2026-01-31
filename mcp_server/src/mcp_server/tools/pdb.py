from __future__ import annotations

import io
import uuid
from typing import Any, Dict, List

from Bio.PDB import PDBParser
from Bio.Data.IUPACData import protein_letters_3to1

from mcp_server.schemas import PDBToFastaInput, ToolResponse, ToolError
from mcp_server.utils.files import ensure_safe_path
from mcp_server.utils.logging import get_logger

logger = get_logger(__name__)


def _three_to_one(resname: str) -> str:
    key = resname.capitalize()
    return protein_letters_3to1.get(key, "X")


def pdb_to_fasta_tool(payload: PDBToFastaInput) -> ToolResponse:
    trace_id = str(uuid.uuid4())
    if not payload.pdb_path and not payload.pdb_text:
        return ToolResponse(
            ok=False,
            data=None,
            error=ToolError(code="INVALID_INPUT", message="pdb_path or pdb_text required"),
            trace_id=trace_id,
        )

    try:
        if payload.pdb_path:
            path = ensure_safe_path(payload.pdb_path)
            pdb_text = path.read_text(encoding="utf-8", errors="ignore")
        else:
            pdb_text = payload.pdb_text or ""
    except FileNotFoundError:
        return ToolResponse(
            ok=False,
            data=None,
            error=ToolError(code="FILE_NOT_FOUND", message="file not found"),
            trace_id=trace_id,
        )
    except ValueError as exc:
        code = str(exc)
        return ToolResponse(
            ok=False,
            data=None,
            error=ToolError(code=code, message="invalid file path or size"),
            trace_id=trace_id,
        )

    parser = PDBParser(QUIET=True)
    fasta_by_chain: Dict[str, str] = {}
    stats: Dict[str, Any] = {}
    warnings: List[str] = []

    try:
        structure = parser.get_structure("pdb", io.StringIO(pdb_text))
    except Exception:
        return ToolResponse(
            ok=False,
            data=None,
            error=ToolError(code="PARSE_ERROR", message="failed to parse PDB"),
            trace_id=trace_id,
        )

    chain_filter = set(payload.chains or [])

    for chain in structure.get_chains():
        chain_id = chain.id.strip() or "?"
        if chain_filter and chain_id not in chain_filter:
            continue
        residues = []
        unknown = 0
        non_std = 0
        for res in chain.get_residues():
            if res.id[0] != " ":
                continue
            aa = _three_to_one(res.get_resname())
            if aa == "X":
                unknown += 1
                non_std += 1
            residues.append(aa)
            if payload.max_residues and len(residues) >= payload.max_residues:
                warnings.append(f"chain {chain_id} truncated to {payload.max_residues}")
                break

        seq = "".join(residues)
        fasta_by_chain[chain_id] = f">{chain_id}\n{seq}"
        stats[chain_id] = {
            "length": len(seq),
            "unknown_residues": unknown,
            "non_standard": non_std,
        }

    return ToolResponse(
        ok=True,
        data={"fasta_by_chain": fasta_by_chain, "stats": stats, "warnings": warnings},
        error=None,
        trace_id=trace_id,
    )
