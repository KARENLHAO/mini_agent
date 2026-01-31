from __future__ import annotations

from typing import Any, Dict

try:
    from mcp.server.fastmcp import FastMCP
except Exception:  # pragma: no cover
    FastMCP = None

from mcp_server.schemas import PDBToFastaInput, AnalyzeFastaInput, CompositeInput
from mcp_server.tools import pdb_to_fasta_tool, analyze_fasta_with_llm, pdb_to_fasta_and_analyze


if FastMCP is None:
    raise RuntimeError("mcp is not installed. Please install mcp to run the server.")

mcp = FastMCP("bioscience-tools")


@mcp.tool()
def pdb_to_fasta(**kwargs: Dict[str, Any]):
    payload = PDBToFastaInput(**kwargs)
    return pdb_to_fasta_tool(payload).dict()


@mcp.tool()
def analyze_fasta_with_llm_tool(**kwargs: Dict[str, Any]):
    payload = AnalyzeFastaInput(**kwargs)
    return analyze_fasta_with_llm(payload).dict()


@mcp.tool()
def pdb_to_fasta_and_analyze_tool(**kwargs: Dict[str, Any]):
    payload = CompositeInput(**kwargs)
    return pdb_to_fasta_and_analyze(payload).dict()


def main() -> None:
    mcp.run()


if __name__ == "__main__":
    main()
