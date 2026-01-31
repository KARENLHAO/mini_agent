from __future__ import annotations

from typing import Any, Dict

from mcp_server.schemas import CompositeInput, ToolResponse, AnalyzeFastaInput, PDBToFastaInput
from mcp_server.tools.pdb import pdb_to_fasta_tool
from mcp_server.tools.llm import analyze_fasta_with_llm


def pdb_to_fasta_and_analyze(payload: CompositeInput) -> ToolResponse:
    pdb_result = pdb_to_fasta_tool(
        PDBToFastaInput(
            pdb_path=payload.pdb_path,
            pdb_text=payload.pdb_text,
            chains=payload.chains,
            max_residues=payload.max_residues,
        )
    )
    if not pdb_result.ok:
        return pdb_result

    fasta_by_chain: Dict[str, str] = pdb_result.data.get("fasta_by_chain", {})
    combined_fasta = "\n".join(fasta_by_chain.values())

    analysis_result = analyze_fasta_with_llm(
        AnalyzeFastaInput(
            fasta=combined_fasta,
            prompt_style=payload.prompt_style,
            model=payload.model,
        )
    )
    # analyze_fasta_with_llm expects fasta; construct a compatible payload
    if analysis_result.ok:
        analysis_data = analysis_result.data
    else:
        analysis_data = {"error": analysis_result.error.dict() if analysis_result.error else None}

    ui_payload = {
        "sections": [
            {"title": "FASTA", "content": fasta_by_chain},
            {"title": "Analysis", "content": analysis_data},
        ]
    }

    if not analysis_result.ok:
        return ToolResponse(
            ok=False,
            data={
                "fasta_by_chain": fasta_by_chain,
                "analysis": analysis_data,
                "ui_payload": ui_payload,
            },
            error=analysis_result.error,
            trace_id=analysis_result.trace_id,
        )

    return ToolResponse(
        ok=True,
        data={
            "fasta_by_chain": fasta_by_chain,
            "analysis": analysis_data,
            "ui_payload": ui_payload,
        },
        error=None,
        trace_id=analysis_result.trace_id,
    )
