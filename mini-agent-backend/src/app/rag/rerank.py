from __future__ import annotations

from typing import List, Tuple

from app.core.config import settings

_reranker = None


def get_reranker():
    global _reranker
    if _reranker is None:
        try:
            from FlagEmbedding import FlagReranker
        except Exception as exc:  # pragma: no cover
            raise RuntimeError("FlagEmbedding not installed") from exc

        _reranker = FlagReranker(settings.bge_rerank_model, use_fp16=True)
    return _reranker


def rerank(query: str, docs: List[str], *, top_n: int = 6) -> List[Tuple[int, float]]:
    """Return list of (index, score) sorted by score desc."""
    if not docs:
        return []
    reranker = get_reranker()
    scores = reranker.compute_score([query] * len(docs), docs)
    pairs = list(enumerate(scores))
    pairs.sort(key=lambda x: x[1], reverse=True)
    return pairs[:top_n]
