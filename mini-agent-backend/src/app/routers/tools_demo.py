from __future__ import annotations

import sys
from pathlib import Path
from typing import Any, AsyncIterator, Dict, Optional

from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse
from pydantic import BaseModel

from app.core.sse import sse

router = APIRouter(prefix="/tools/demo", tags=["tools-demo"])


# Make mcp_server importable without installation
_repo_root = Path(__file__).resolve().parents[4]
_mcp_src = _repo_root / "mcp_server" / "src"
if _mcp_src.exists():
    sys.path.append(str(_mcp_src))

try:
    from mcp_server.schemas import PDBToFastaInput, AnalyzeFastaInput, CompositeInput
    from mcp_server.tools.pdb import pdb_to_fasta_tool
    from mcp_server.tools.llm import analyze_fasta_with_llm
    from mcp_server.tools.composite import pdb_to_fasta_and_analyze
except Exception:  # pragma: no cover
    pdb_to_fasta_tool = None
    analyze_fasta_with_llm = None
    pdb_to_fasta_and_analyze = None


class DemoRequest(BaseModel):
    pdb_path: Optional[str] = None
    pdb_text: Optional[str] = None
    prompt_style: str = "normal"


@router.post("/pdb")
async def pdb_demo(req: DemoRequest) -> Dict[str, Any]:
    if pdb_to_fasta_and_analyze is None:
        raise HTTPException(status_code=501, detail="mcp_server not installed")

    result = pdb_to_fasta_and_analyze(
        CompositeInput(
            pdb_path=req.pdb_path,
            pdb_text=req.pdb_text,
            prompt_style=req.prompt_style,
        )
    )
    return result.dict()


@router.post("/pdb/stream")
async def pdb_demo_stream(req: DemoRequest):
    if pdb_to_fasta_tool is None or analyze_fasta_with_llm is None:
        raise HTTPException(status_code=501, detail="mcp_server not installed")

    async def gen() -> AsyncIterator[str]:
        call_id_fasta = "pdb_to_fasta"
        fasta_res = pdb_to_fasta_tool(
            PDBToFastaInput(pdb_path=req.pdb_path, pdb_text=req.pdb_text)
        )
        yield sse("tool_call", {"call_id": call_id_fasta, "name": "pdb_to_fasta", "arguments": req.dict()})
        yield sse("tool_result", {"call_id": call_id_fasta, "result": fasta_res.dict()})

        if fasta_res.ok:
            fasta_by_chain = fasta_res.data.get("fasta_by_chain", {})
            combined = "\n".join(fasta_by_chain.values())
            call_id_analyze = "analyze_fasta"
            yield sse(
                "tool_call",
                {
                    "call_id": call_id_analyze,
                    "name": "analyze_fasta_with_llm",
                    "arguments": {"prompt_style": req.prompt_style},
                },
            )
            analysis_res = analyze_fasta_with_llm(
                AnalyzeFastaInput(fasta=combined, prompt_style=req.prompt_style)
            )
            yield sse("tool_result", {"call_id": call_id_analyze, "result": analysis_res.dict()})

        yield sse("done", {})

    return StreamingResponse(gen(), media_type="text/event-stream")
