from __future__ import annotations

from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field


class ToolError(BaseModel):
    code: str
    message: str


class ToolResponse(BaseModel):
    ok: bool
    data: Optional[Dict[str, Any]] = None
    error: Optional[ToolError] = None
    trace_id: str


class PDBToFastaInput(BaseModel):
    pdb_path: Optional[str] = None
    pdb_text: Optional[str] = None
    chains: Optional[List[str]] = None
    max_residues: Optional[int] = Field(default=None, ge=1)


class AnalyzeFastaInput(BaseModel):
    fasta: str
    prompt_style: str = "normal"
    model: Optional[str] = None


class CompositeInput(BaseModel):
    pdb_path: Optional[str] = None
    pdb_text: Optional[str] = None
    chains: Optional[List[str]] = None
    max_residues: Optional[int] = None
    prompt_style: str = "normal"
    model: Optional[str] = None
