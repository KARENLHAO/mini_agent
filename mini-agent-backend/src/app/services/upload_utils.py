from __future__ import annotations

from pathlib import Path
from typing import Iterable

from fastapi import HTTPException, UploadFile

ALLOWED_SUFFIXES: list[str] = [
    ".md",
    ".txt",
    ".pdf",
    ".docx",
    ".xlsx",
    ".csv",
    ".png",
    ".jpg",
    ".jpeg",
    ".gif",
    ".zip",
    ".tar",
    ".tar.gz",
    ".tgz",
    ".tar.bz2",
    ".tbz2",
    ".tar.xz",
    ".txz",
    ".pdb",
    ".cif",
    ".mmcif",
    ".smi",
]

MAX_UPLOAD_BYTES = 20 * 1024 * 1024  # 20MB


def is_allowed_filename(filename: str, *, allowed: Iterable[str] | None = None) -> bool:
    lower = filename.lower()
    allow = list(allowed or ALLOWED_SUFFIXES)
    return any(lower.endswith(suffix) for suffix in allow)


def pick_suffix(filename: str, *, allowed: Iterable[str] | None = None) -> str:
    lower = filename.lower()
    allow = list(allowed or ALLOWED_SUFFIXES)
    for suffix in allow:
        if lower.endswith(suffix):
            return suffix
    return Path(filename).suffix or ".txt"


def save_upload(file: UploadFile, target_path: Path) -> int:
    size = 0
    with target_path.open("wb") as f:
        while True:
            chunk = file.file.read(1024 * 1024)
            if not chunk:
                break
            size += len(chunk)
            if size > MAX_UPLOAD_BYTES:
                raise HTTPException(status_code=413, detail="File too large")
            f.write(chunk)
    return size
