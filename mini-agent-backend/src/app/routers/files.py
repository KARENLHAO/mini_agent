from __future__ import annotations

import uuid
from pathlib import Path
from typing import Any, Dict, List

from fastapi import APIRouter, Depends, File, HTTPException, Request, UploadFile
from fastapi.responses import FileResponse
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models import Message
from app.db.models_files import ConversationFile, FileRecord
from app.db.session import get_db
from app.services.artifact_registry import ArtifactRegistry
from app.services.upload_utils import is_allowed_filename, pick_suffix, save_upload

router = APIRouter(prefix="/api/conversations", tags=["files"])


def _get_user_id(request: Request) -> str:
    return request.headers.get("x-user-id", "default")


@router.post("/{conversation_id}/files")
async def upload_conversation_file(
    conversation_id: str,
    request: Request,
    file: UploadFile = File(...),
    db: AsyncSession = Depends(get_db),
) -> Dict[str, Any]:
    user_id = _get_user_id(request)
    file_id = str(uuid.uuid4())
    filename = file.filename or f"file-{file_id}.bin"
    suffix = pick_suffix(filename)
    if not is_allowed_filename(filename):
        raise HTTPException(status_code=400, detail="File type not allowed")

    upload_dir = Path("./data/uploads")
    upload_dir.mkdir(parents=True, exist_ok=True)
    tmp_path = upload_dir / f"{file_id}{suffix}"
    size = save_upload(file, tmp_path)

    message_id = str(uuid.uuid4())
    db.add(
        Message(
            id=message_id,
            conversation_id=conversation_id,
            role="user",
            content=f"[file upload] {filename}",
        )
    )
    await db.commit()

    registry = ArtifactRegistry(db)
    attachments = await registry.register_artifacts(
        user_id=user_id,
        conversation_id=conversation_id,
        message_id=message_id,
        tool_name="user_upload",
        artifacts=[
            {
                "path": str(tmp_path),
                "name": filename,
                "mime": file.content_type or "application/octet-stream",
                "role": "uploaded",
            }
        ],
    )
    try:
        tmp_path.unlink(missing_ok=True)
    except Exception:
        pass
    if not attachments:
        raise HTTPException(status_code=400, detail="Failed to register file")

    return attachments[0]


@router.get("/{conversation_id}/files")
async def list_files(
    conversation_id: str,
    request: Request,
    db: AsyncSession = Depends(get_db),
) -> List[Dict[str, Any]]:
    user_id = _get_user_id(request)
    rs = await db.execute(
        select(FileRecord, ConversationFile)
        .join(ConversationFile, FileRecord.file_id == ConversationFile.file_id)
        .where(ConversationFile.conversation_id == conversation_id)
        .where(FileRecord.owner_user_id == user_id)
        .order_by(ConversationFile.created_at.desc())
    )

    items = []
    for file_row, convo_row in rs.all():
        preview = {
            "status": file_row.preview_status,
            "line_count": file_row.text_line_count,
            "preview_line_count": file_row.preview_line_count,
            "preview_char_count": file_row.preview_char_count,
        }
        if file_row.preview_status == "inline":
            preview["content"] = file_row.preview_text or ""

        items.append(
            {
                "file_id": file_row.file_id,
                "name": file_row.name,
                "mime": file_row.mime,
                "size_bytes": file_row.size_bytes,
                "role": convo_row.role,
                "tool_name": convo_row.tool_name,
                "download_url": f"/api/conversations/{conversation_id}/files/{file_row.file_id}/download",
                "preview": preview,
            }
        )

    return items


@router.get("/{conversation_id}/files/{file_id}/download")
async def download_file(
    conversation_id: str,
    file_id: str,
    request: Request,
    db: AsyncSession = Depends(get_db),
):
    user_id = _get_user_id(request)
    rs = await db.execute(
        select(FileRecord, ConversationFile)
        .join(ConversationFile, FileRecord.file_id == ConversationFile.file_id)
        .where(ConversationFile.conversation_id == conversation_id)
        .where(FileRecord.file_id == file_id)
        .where(FileRecord.owner_user_id == user_id)
    )
    row = rs.first()
    if not row:
        raise HTTPException(status_code=404, detail="file not found")
    file_row: FileRecord = row[0]

    path = Path(file_row.storage_uri)
    if not path.exists():
        raise HTTPException(status_code=404, detail="file missing")

    return FileResponse(
        path,
        media_type=file_row.mime,
        filename=file_row.name,
    )


@router.get("/{conversation_id}/files/{file_id}/preview")
async def preview_file(
    conversation_id: str,
    file_id: str,
    request: Request,
    db: AsyncSession = Depends(get_db),
) -> Dict[str, Any]:
    user_id = _get_user_id(request)
    rs = await db.execute(
        select(FileRecord, ConversationFile)
        .join(ConversationFile, FileRecord.file_id == ConversationFile.file_id)
        .where(ConversationFile.conversation_id == conversation_id)
        .where(FileRecord.file_id == file_id)
        .where(FileRecord.owner_user_id == user_id)
    )
    row = rs.first()
    if not row:
        raise HTTPException(status_code=404, detail="file not found")

    file_row: FileRecord = row[0]
    preview = {
        "status": file_row.preview_status,
        "line_count": file_row.text_line_count,
        "preview_line_count": file_row.preview_line_count,
        "preview_char_count": file_row.preview_char_count,
    }
    if file_row.preview_status == "inline":
        preview["content"] = file_row.preview_text or ""

    return {
        "file_id": file_row.file_id,
        "name": file_row.name,
        "mime": file_row.mime,
        "size_bytes": file_row.size_bytes,
        "download_url": f"/api/conversations/{conversation_id}/files/{file_row.file_id}/download",
        "preview": preview,
    }
