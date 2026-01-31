from __future__ import annotations

import importlib.util
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional, Tuple

from app.core.config import settings
from app.mcp_server.registry import Tool


@dataclass
class LocalToolSpec:
    name: str
    description: str
    input_schema: Dict[str, Any]
    invoke: Any


class LocalToolLoader:
    def __init__(self, root: Optional[Path] = None) -> None:
        self.root = root or Path(settings.tools_dir)
        self._cache: List[Tool] = []
        self._signature: str = ""

    def _iter_tool_files(self) -> Iterable[Path]:
        if not self.root.exists():
            return []
        return [p for p in self.root.glob("*.py") if not p.name.startswith("_")]

    def _signature_value(self) -> str:
        files = list(self._iter_tool_files())
        parts = [f"{p.name}:{p.stat().st_mtime}" for p in sorted(files)]
        return "|".join(parts)

    def load(self) -> Tuple[List[Tool], str]:
        signature = self._signature_value()
        if signature == self._signature and self._cache:
            return self._cache, self._signature

        tools: List[Tool] = []
        for path in self._iter_tool_files():
            mod = _load_module(path)
            tool = _extract_tool(mod)
            if tool:
                tools.append(tool)
        self._cache = tools
        self._signature = signature
        return tools, signature


def _load_module(path: Path):
    module_name = f"local_tool_{path.stem}_{int(path.stat().st_mtime)}"
    spec = importlib.util.spec_from_file_location(module_name, path)
    if spec is None or spec.loader is None:
        return None
    _ensure_backend_path()
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _ensure_backend_path() -> None:
    repo_root = Path(settings.tools_dir).resolve().parent
    backend_src = repo_root / "mini-agent-backend" / "src"
    if backend_src.exists() and str(backend_src) not in sys.path:
        sys.path.append(str(backend_src))


def _extract_tool(module) -> Optional[Tool]:
    if module is None:
        return None

    if hasattr(module, "get_tool"):
        tool = module.get_tool()
        if isinstance(tool, Tool):
            return tool

    if hasattr(module, "TOOL"):
        tool_dict = getattr(module, "TOOL")
        if isinstance(tool_dict, dict) and callable(tool_dict.get("invoke")):
            return Tool(
                name=tool_dict["name"],
                description=tool_dict.get("description", ""),
                input_schema=tool_dict.get("input_schema", {}),
                invoke=tool_dict["invoke"],
            )

    if hasattr(module, "run") and hasattr(module, "NAME"):
        return Tool(
            name=getattr(module, "NAME"),
            description=getattr(module, "DESCRIPTION", ""),
            input_schema=getattr(module, "INPUT_SCHEMA", {}),
            invoke=getattr(module, "run"),
        )

    return None
