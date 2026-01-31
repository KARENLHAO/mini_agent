from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, Iterable, List, Optional, Tuple

from app.core.config import settings


_SECTION_RE = re.compile(r"^##\s+(.*)$", re.MULTILINE)
_TOKEN_RE = re.compile(r"[a-zA-Z0-9_]+")


@dataclass
class SkillDoc:
    name: str
    path: Path
    purpose: str
    description: str
    tools: List[str]
    content: str


class SkillIndex:
    def __init__(self, root: Optional[Path] = None) -> None:
        self.root = root or Path(settings.skills_dir)
        self._cache: Dict[str, SkillDoc] = {}
        self._mtime: float = 0.0

    def _iter_skill_files(self) -> Iterable[Path]:
        if not self.root.exists():
            return []
        return self.root.rglob("*.skill.md")

    def _load(self) -> None:
        files = list(self._iter_skill_files())
        latest = max((f.stat().st_mtime for f in files), default=0.0)
        if latest <= self._mtime and self._cache:
            return

        cache: Dict[str, SkillDoc] = {}
        for path in files:
            content = path.read_text(encoding="utf-8", errors="ignore")
            sections = _split_sections(content)
            purpose = sections.get("Purpose", "").strip()
            description = (purpose + "\n" + sections.get("When to Use / When NOT to Use", "")).strip()
            tools = _parse_tools(sections.get("Tools Used (MCP)", ""))
            name = path.stem.replace(".skill", "")
            cache[str(path)] = SkillDoc(
                name=name,
                path=path,
                purpose=purpose,
                description=description,
                tools=tools,
                content=content,
            )

        self._cache = cache
        self._mtime = latest

    def find_best(self, query: str) -> Optional[SkillDoc]:
        self._load()
        if not self._cache:
            return None

        query_tokens = _tokens(query)
        if not query_tokens:
            return None

        # Step1: choose by filename similarity
        scored: List[Tuple[float, SkillDoc]] = []
        for doc in self._cache.values():
            file_tokens = _tokens(doc.path.stem)
            score = _jaccard(query_tokens, file_tokens)
            scored.append((score, doc))

        scored.sort(key=lambda x: x[0], reverse=True)
        best_score, best_doc = scored[0]
        if best_score < 0.05:
            return None

        # Step2: confirm by description similarity
        desc_score = _jaccard(query_tokens, _tokens(best_doc.description))
        if desc_score < 0.05:
            return None
        return best_doc


def _split_sections(content: str) -> Dict[str, str]:
    matches = list(_SECTION_RE.finditer(content))
    if not matches:
        return {}

    sections: Dict[str, str] = {}
    for idx, match in enumerate(matches):
        start = match.end()
        end = matches[idx + 1].start() if idx + 1 < len(matches) else len(content)
        title = match.group(1).strip()
        sections[title] = content[start:end].strip()
    return sections


def _parse_tools(section_text: str) -> List[str]:
    tools = []
    for line in section_text.splitlines():
        line = line.strip()
        if "`" in line:
            parts = re.findall(r"`([^`]+)`", line)
            tools.extend(parts)
    return [t for t in tools if t]


def _tokens(text: str) -> List[str]:
    return [t.lower() for t in _TOKEN_RE.findall(text)]


def _jaccard(a: List[str], b: List[str]) -> float:
    if not a or not b:
        return 0.0
    sa, sb = set(a), set(b)
    return len(sa & sb) / max(len(sa | sb), 1)
