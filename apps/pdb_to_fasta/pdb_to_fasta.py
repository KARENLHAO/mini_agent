#!/home/vscode/.conda/envs/tools/bin/python
# -*- coding: utf-8 -*-

from __future__ import annotations

import argparse
from pathlib import Path
from typing import Iterable, List, Optional, Set, Tuple

from Bio.PDB import PDBParser, MMCIFParser, PPBuilder


def load_structure(struct_path: Path):
    """Load PDB or mmCIF structure with Biopython."""
    suffix = struct_path.suffix.lower()
    structure_id = struct_path.stem

    if suffix in [".pdb", ".ent"]:
        parser = PDBParser(QUIET=True)
        return parser.get_structure(structure_id, str(struct_path))
    if suffix in [".cif", ".mmcif"]:
        parser = MMCIFParser(QUIET=True)
        return parser.get_structure(structure_id, str(struct_path))

    raise ValueError(
        f"Unsupported file suffix: {struct_path.suffix}. Expect .pdb/.ent/.cif/.mmcif"
    )


def normalize_chain_ids(chains: Optional[str]) -> Optional[Set[str]]:
    if not chains:
        return None
    items = [c.strip() for c in chains.split(",") if c.strip()]
    return set(items) if items else None


def extract_chain_sequences(
    struct_path: Path,
    take_first_model: bool = True,
    chain_allowlist: Optional[Set[str]] = None,
) -> List[Tuple[str, str]]:
    """
    Return list of (header, sequence) for each chain.
    Uses PPBuilder to build peptides (continuous segments) and concatenates segments per chain.
    """
    structure = load_structure(struct_path)
    ppb = PPBuilder()

    models = list(structure.get_models())
    if not models:
        return []
    model = models[0] if take_first_model else None

    out: List[Tuple[str, str]] = []

    if take_first_model:
        chains_iter = list(model.get_chains())
    else:
        # 合并所有 model 的链（不常用；这里简单取每个 model 都遍历）
        chains_iter = []
        for m in models:
            chains_iter.extend(list(m.get_chains()))

    # 用 (chain_id) 去重（take_first_model=False 时避免重复）
    seen: Set[str] = set()

    for chain in chains_iter:
        cid = str(chain.id)
        if chain_allowlist is not None and cid not in chain_allowlist:
            continue
        if cid in seen:
            continue
        seen.add(cid)

        peptides = ppb.build_peptides(chain)
        if not peptides:
            # 可能是非蛋白链/无法识别氨基酸残基
            continue

        # 将一个链上的多个连续片段拼成一条序列
        seq = "".join(str(pp.get_sequence()) for pp in peptides)

        header = f"{struct_path.stem}|chain={cid}"
        out.append((header, seq))

    return out


def write_fasta(
    records: List[Tuple[str, str]], out_fasta: Path, wrap: int = 80
) -> None:
    out_fasta.parent.mkdir(parents=True, exist_ok=True)
    with out_fasta.open("w", encoding="utf-8") as f:
        for header, seq in records:
            f.write(f">{header}\n")
            if wrap and wrap > 0:
                for i in range(0, len(seq), wrap):
                    f.write(seq[i : i + wrap] + "\n")
            else:
                f.write(seq + "\n")


def main():
    ap = argparse.ArgumentParser(
        description="Extract protein sequences from PDB/mmCIF and write FASTA."
    )
    ap.add_argument(
        "-i", "--input", required=True, help="Input structure file (.pdb/.cif/.mmcif)"
    )
    ap.add_argument(
        "-o", "--output", required=True, help="Output FASTA file path (.fasta/.fa)"
    )
    ap.add_argument(
        "--chains",
        default=None,
        help="Comma-separated chain IDs to include (e.g., A,B). Default: all protein chains.",
    )
    ap.add_argument(
        "--all-models",
        action="store_true",
        help="If set, iterate all models (not recommended). Default: only first model.",
    )
    ap.add_argument(
        "--wrap",
        type=int,
        default=80,
        help="FASTA line wrap length. Set 0 to disable wrapping.",
    )
    args = ap.parse_args()

    in_path = Path(args.input).expanduser().resolve()
    out_path = Path(args.output).expanduser().resolve()

    if not in_path.exists():
        raise FileNotFoundError(str(in_path))

    chain_allowlist = normalize_chain_ids(args.chains)
    take_first_model = not args.all_models

    records = extract_chain_sequences(
        in_path,
        take_first_model=take_first_model,
        chain_allowlist=chain_allowlist,
    )

    if not records:
        raise RuntimeError(
            "No protein sequences extracted. Check input file or chain selection."
        )

    write_fasta(records, out_path, wrap=args.wrap)
    print(f"[OK] Wrote {len(records)} chain sequence(s) to: {out_path}")


if __name__ == "__main__":
    main()
