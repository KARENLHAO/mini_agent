from __future__ import annotations

from typing import List

import chromadb

from app.core.config import settings
from app.rag.chunking import chunk_text
from app.rag.embeddings import get_embedder


def get_chroma_client() -> chromadb.PersistentClient:
    return chromadb.PersistentClient(path=settings.chroma_dir)


def get_collection():
    client = get_chroma_client()
    return client.get_or_create_collection("kb")


def index_document(
    *, file_id: str, filename: str, content: str, chunk_size: int = 1200
) -> int:
    """Split document, embed, and upsert into Chroma. Returns chunk count."""
    chunks = chunk_text(content, max_chars=chunk_size, overlap=120)
    if not chunks:
        return 0

    embedder = get_embedder()
    embeddings = embedder.encode(chunks, batch_size=16)

    ids = [f"{file_id}:{idx}" for idx in range(len(chunks))]
    metadatas = [
        {"file_id": file_id, "filename": filename, "chunk_id": idx}
        for idx in range(len(chunks))
    ]

    collection = get_collection()
    collection.upsert(ids=ids, embeddings=embeddings, documents=chunks, metadatas=metadatas)
    return len(chunks)


def delete_document(file_id: str) -> None:
    collection = get_collection()
    collection.delete(where={"file_id": file_id})
