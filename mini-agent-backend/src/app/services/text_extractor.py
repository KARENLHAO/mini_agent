from __future__ import annotations

from pathlib import Path
from typing import Optional, Tuple


TEXT_EXTENSIONS = {
    ".md",
    ".txt",
    ".csv",
    ".tsv",
    ".json",
    ".yaml",
    ".yml",
    ".log",
    ".smi",
    ".smiles",
    ".pdb",
    ".cif",
    ".mmcif",
}

PDF_EXTENSIONS = {".pdf"}
DOCX_EXTENSIONS = {".docx"}
XLSX_EXTENSIONS = {".xlsx"}


def extract_text(path: Path) -> Tuple[Optional[str], str]:
    """
    Returns (text, status). status:
      - ok: extracted text
      - unsupported: not a text-like format
      - error: extraction failed
    """
    suffix = path.suffix.lower()

    if suffix in TEXT_EXTENSIONS:
        try:
            return path.read_text(encoding="utf-8", errors="ignore"), "ok"
        except Exception:
            return None, "error"

    if suffix in PDF_EXTENSIONS:
        try:
            from pypdf import PdfReader

            reader = PdfReader(str(path))
            chunks = []
            for page in reader.pages:
                text = page.extract_text() or ""
                if text:
                    chunks.append(text)
            return "\n".join(chunks), "ok"
        except Exception:
            return None, "error"

    if suffix in DOCX_EXTENSIONS:
        try:
            from docx import Document

            doc = Document(str(path))
            text = "\n".join([para.text for para in doc.paragraphs if para.text])
            return text, "ok"
        except Exception:
            return None, "error"

    if suffix in XLSX_EXTENSIONS:
        try:
            from openpyxl import load_workbook

            wb = load_workbook(str(path), read_only=True, data_only=True)
            rows = []
            for sheet in wb.worksheets:
                for row in sheet.iter_rows(values_only=True):
                    rows.append(
                        "\t".join("" if cell is None else str(cell) for cell in row)
                    )
            return "\n".join(rows), "ok"
        except Exception:
            return None, "error"

    return None, "unsupported"
