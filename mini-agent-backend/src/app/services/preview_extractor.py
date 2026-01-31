from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Optional

TEXT_EXTENSIONS = {
    ".md",
    ".fasta",
    ".fa",
    ".faa",
    ".fna",
    ".pdb",
    ".cif",
    ".mmcif",
    ".txt",
    ".csv",
    ".tsv",
    ".smi",
    ".smiles",
    ".json",
    ".yaml",
    ".yml",
    ".log",
}

MAX_INLINE_LINES = 50
MAX_INLINE_CHARS = 20000
MAX_INLINE_BYTES = 200000


@dataclass
class PreviewResult:
    status: str
    line_count: Optional[int] = None
    preview_line_count: Optional[int] = None
    preview_char_count: Optional[int] = None
    preview_text: Optional[str] = None


def extract_preview(path: Path, mime: str | None = None) -> PreviewResult:
    ext = path.suffix.lower()
    is_text = ext in TEXT_EXTENSIONS or (mime or "").startswith("text/")

    if not is_text:
        return PreviewResult(status="binary")

    try:
        total_bytes = 0
        line_count = 0
        char_count = 0
        lines: list[str] = []

        with path.open("rb") as f:
            for raw in f:
                total_bytes += len(raw)
                if total_bytes > MAX_INLINE_BYTES:
                    return PreviewResult(
                        status="too_large",
                        line_count=line_count,
                        preview_line_count=len(lines),
                        preview_char_count=char_count,
                    )

                try:
                    line = raw.decode("utf-8")
                except UnicodeDecodeError:
                    return PreviewResult(status="binary")

                line_count += 1
                if line_count > MAX_INLINE_LINES:
                    return PreviewResult(
                        status="too_long",
                        line_count=line_count,
                        preview_line_count=len(lines),
                        preview_char_count=char_count,
                    )

                char_count += len(line)
                if char_count > MAX_INLINE_CHARS:
                    return PreviewResult(
                        status="too_large",
                        line_count=line_count,
                        preview_line_count=len(lines),
                        preview_char_count=char_count,
                    )

                lines.append(line.rstrip("\n"))

        preview_text = "\n".join(lines)
        return PreviewResult(
            status="inline",
            line_count=line_count,
            preview_line_count=len(lines),
            preview_char_count=char_count,
            preview_text=preview_text,
        )
    except Exception:
        return PreviewResult(status="error")
