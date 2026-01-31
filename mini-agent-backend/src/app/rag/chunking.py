from __future__ import annotations

from typing import List


def chunk_text(text: str, *, max_chars: int = 1200, overlap: int = 120) -> List[str]:
    """Simple chunker that keeps paragraph boundaries when possible."""
    text = text.replace("\r\n", "\n").strip()
    if not text:
        return []

    paragraphs = [p.strip() for p in text.split("\n\n") if p.strip()]
    chunks: List[str] = []
    current = ""

    def flush():
        nonlocal current
        if current:
            chunks.append(current)
            current = ""

    for para in paragraphs:
        if len(current) + len(para) + 2 <= max_chars:
            current = f"{current}\n\n{para}".strip()
        else:
            flush()
            if len(para) <= max_chars:
                current = para
            else:
                # hard split long paragraph
                start = 0
                while start < len(para):
                    end = start + max_chars
                    chunks.append(para[start:end])
                    start = end - overlap if end - overlap > start else end

    flush()

    # apply overlap between chunks
    if overlap > 0 and len(chunks) > 1:
        overlapped: List[str] = []
        for idx, chunk in enumerate(chunks):
            if idx == 0:
                overlapped.append(chunk)
            else:
                prev = overlapped[-1]
                prefix = prev[-overlap:] if len(prev) > overlap else prev
                overlapped.append(f"{prefix}\n{chunk}")
        return overlapped

    return chunks
