from __future__ import annotations

from typing import List

from app.core.config import settings

_embedder = None


def get_embedder():
    global _embedder
    if _embedder is None:
        try:
            from FlagEmbedding import FlagModel
        except Exception as exc:  # pragma: no cover - depends on env
            raise RuntimeError("FlagEmbedding not installed") from exc

        _embedder = FlagModel(settings.bge_embed_model, use_fp16=True)
    return _embedder


def embed_texts(texts: List[str]):
    embedder = get_embedder()
    return embedder.encode(texts, batch_size=16)
