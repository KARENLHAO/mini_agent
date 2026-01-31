from __future__ import annotations

from typing import Any, Dict, List, Optional

from app.rag.indexer import get_collection
from app.rag.embeddings import embed_texts
from app.rag.rerank import rerank


def retrieve(
    query: str,
    *,
    attached_file_ids: Optional[List[str]] = None,
    top_k: int = 12,
    rerank_top_n: int = 6,
) -> List[Dict[str, Any]]:
    collection = get_collection()
    embedding = embed_texts([query])[0]

    where = None
    if attached_file_ids:
        where = {"file_id": {"$in": attached_file_ids}}

    result = collection.query(
        query_embeddings=[embedding],
        n_results=top_k,
        where=where,
        include=["documents", "metadatas", "distances"],
    )

    documents = result.get("documents", [[]])[0]
    metadatas = result.get("metadatas", [[]])[0]
    distances = result.get("distances", [[]])[0]

    if not documents:
        return []

    ranked = rerank(query, documents, top_n=rerank_top_n)
    items: List[Dict[str, Any]] = []

    for idx, score in ranked:
        meta = metadatas[idx] or {}
        items.append(
            {
                "text": documents[idx],
                "score": score,
                "file_id": meta.get("file_id"),
                "filename": meta.get("filename"),
                "chunk_id": meta.get("chunk_id"),
                "distance": distances[idx] if idx < len(distances) else None,
            }
        )

    return items
