from __future__ import annotations

import hashlib
import mimetypes
import shutil
import uuid
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional

from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models_files import ConversationFile, FileRecord, MessageAttachment
from app.services.preview_extractor import PreviewResult, extract_preview

SAFE_PATHS = [Path("./data").resolve(), Path("./tmp").resolve(), Path("./uploads").resolve()]
MAX_FILE_SIZE = 50 * 1024 * 1024  # 50MB
ALLOWED_EXTENSIONS = {
    ".md",
    ".pdb",
    ".cif",
    ".mmcif",
    ".fasta",
    ".fa",
    ".faa",
    ".fna",
    ".txt",
    ".csv",
    ".tsv",
    ".smi",
    ".smiles",
    ".json",
    ".yaml",
    ".yml",
    ".log",
    ".pdf",
    ".docx",
    ".xlsx",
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
}
ALLOWED_MIME_PREFIX = ("text/", "application/", "chemical/", "image/")


def _is_safe(path: Path) -> bool:
    try:
        resolved = path.resolve()
    except Exception:
        return False
    return any(str(resolved).startswith(str(root)) for root in SAFE_PATHS)


def _sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def _artifact_dir(user_id: str, conversation_id: str, file_id: str) -> Path:
    base = Path("./data/artifacts")
    return base / f"u_{user_id}" / f"c_{conversation_id}" / f"f_{file_id}"


@dataclass
class Attachment:
    file_id: str
    name: str
    mime: str
    size_bytes: int
    download_url: str
    preview: Dict[str, Any]

    def to_dict(self) -> Dict[str, Any]:
        return {
            "file_id": self.file_id,
            "name": self.name,
            "mime": self.mime,
            "size_bytes": self.size_bytes,
            "download_url": self.download_url,
            "preview": self.preview,
        }


class ArtifactRegistry:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def register_artifacts(
        self,
        *,
        user_id: str,
        conversation_id: str,
        message_id: str,
        tool_name: str,
        artifacts: List[Dict[str, Any]],
    ) -> List[Dict[str, Any]]:
        attachments: List[Attachment] = []

        for item in artifacts:
            src = Path(item.get("path", ""))
            if not src or not src.exists():
                continue
            if not _is_safe(src):
                continue

            file_id = str(uuid.uuid4())
            name = item.get("name") or src.name
            role = item.get("role") or "generated"

            dest_dir = _artifact_dir(user_id, conversation_id, file_id)
            dest_dir.mkdir(parents=True, exist_ok=True)
            dest = dest_dir / name

            shutil.copy2(src, dest)

            size_bytes = dest.stat().st_size
            if size_bytes > MAX_FILE_SIZE:
                continue

            mime = item.get("mime") or mimetypes.guess_type(dest.name)[0] or "application/octet-stream"
            if not _is_mime_allowed(mime, dest):
                continue
            sha = _sha256(dest)

            preview = extract_preview(dest, mime)

            file_record = FileRecord(
                file_id=file_id,
                owner_user_id=user_id,
                name=name,
                mime=mime,
                size_bytes=size_bytes,
                sha256=sha,
                storage_uri=str(dest),
                preview_status=preview.status,
                text_line_count=preview.line_count,
                preview_line_count=preview.preview_line_count,
                preview_char_count=preview.preview_char_count,
                preview_text=preview.preview_text,
            )
            self.db.add(file_record)
            self.db.add(
                ConversationFile(
                    conversation_id=conversation_id,
                    file_id=file_id,
                    role=role,
                    tool_name=tool_name,
                )
            )
            self.db.add(MessageAttachment(message_id=message_id, file_id=file_id))

            preview_payload = _preview_payload(preview)
            download_url = (
                f"/api/conversations/{conversation_id}/files/{file_id}/download"
            )
            attachments.append(
                Attachment(
                    file_id=file_id,
                    name=name,
                    mime=mime,
                    size_bytes=size_bytes,
                    download_url=download_url,
                    preview=preview_payload,
                )
            )

        if attachments:
            await self.db.commit()

        return [att.to_dict() for att in attachments]


def build_preview_block(attachments: Iterable[Dict[str, Any]]) -> Optional[str]:
    blocks: List[str] = []
    for att in attachments:
        preview = att.get("preview") or {}
        if preview.get("status") != "inline":
            continue
        blocks.append(
            "\n".join(
                [
                    "- file_id: " + att.get("file_id", ""),
                    f"  name: {att.get('name', '')}",
                    f"  mime: {att.get('mime', '')}",
                    f"  line_count: {preview.get('line_count')}",
                    "  content:",
                    "    " + (preview.get("content", "").replace("\n", "\n    ")),
                ]
            )
        )
    if not blocks:
        return None
    return "[ATTACHMENT_PREVIEW]\n" + "\n".join(blocks) + "\n[/ATTACHMENT_PREVIEW]"


def _preview_payload(preview: PreviewResult) -> Dict[str, Any]:
    payload: Dict[str, Any] = {
        "status": preview.status,
        "line_count": preview.line_count,
        "preview_line_count": preview.preview_line_count,
        "preview_char_count": preview.preview_char_count,
    }
    if preview.status == "inline":
        payload["content"] = preview.preview_text or ""
    return payload


def _is_mime_allowed(mime: str, path: Path) -> bool:
    if mime.startswith(ALLOWED_MIME_PREFIX):
        return True
    return path.suffix.lower() in ALLOWED_EXTENSIONS
