from __future__ import annotations

import os
from pathlib import Path
from typing import Iterable

SAFE_PATHS = [
    Path("./data").resolve(),
    Path("./tmp").resolve(),
    Path("./uploads").resolve(),
]

MAX_FILE_SIZE = 10 * 1024 * 1024  # 10MB


def is_within(path: Path, roots: Iterable[Path]) -> bool:
    try:
        path = path.resolve()
    except Exception:
        return False
    return any(str(path).startswith(str(root)) for root in roots)


def ensure_safe_path(path_str: str) -> Path:
    path = Path(path_str).expanduser()
    if not is_within(path, SAFE_PATHS):
        raise ValueError("INVALID_PATH")
    if not path.exists():
        raise FileNotFoundError("FILE_NOT_FOUND")
    if path.is_dir():
        raise ValueError("INVALID_INPUT")
    size = os.path.getsize(path)
    if size > MAX_FILE_SIZE:
        raise ValueError("FILE_TOO_LARGE")
    return path
