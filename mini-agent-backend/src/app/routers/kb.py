from __future__ import annotations

import uuid
from pathlib import Path
from typing import List, Optional

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.db.models import KBFile, Message
from app.db.session import get_db
from app.rag.indexer import index_document
from app.schemas.kb import KBFileOut
from app.services.artifact_registry import ArtifactRegistry
from app.services.text_extractor import extract_text
from app.services.upload_utils import is_allowed_filename, pick_suffix, save_upload

router = APIRouter(prefix="/kb", tags=["kb"])


@router.post("/files")
async def upload_file(
    file: UploadFile = File(...),
    conversation_id: Optional[str] = Form(default=None),
    db: AsyncSession = Depends(get_db),
) -> KBFileOut:
    file_id = str(uuid.uuid4())
    filename = file.filename or f"file-{file_id}.txt"
    suffix = pick_suffix(filename)
    if not is_allowed_filename(filename):
        raise HTTPException(status_code=400, detail="File type not allowed")
    safe_name = f"{file_id}{suffix}"

    target_path = Path(settings.kb_dir) / safe_name
    size = save_upload(file, target_path)

    content, status = extract_text(target_path)
    if content and status == "ok":
        index_document(file_id=file_id, filename=filename, content=content)

    kb = KBFile(
        id=file_id,
        filename=filename,
        path=str(target_path),
        mime_type=file.content_type or "text/plain",
        size=size,
    )
    db.add(kb)
    await db.commit()
    await db.refresh(kb)

    # Optional: register into conversation file index
    if conversation_id:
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
        await registry.register_artifacts(
            user_id="default",
            conversation_id=conversation_id,
            message_id=message_id,
            tool_name="kb_upload",
            artifacts=[
                {
                    "path": str(target_path),
                    "name": filename,
                    "mime": file.content_type or "text/plain",
                    "role": "uploaded",
                }
            ],
        )

    return KBFileOut(
        id=kb.id,
        name=kb.filename,
        size=kb.size,
        mime=kb.mime_type,
        created_at=kb.created_at,
    )


@router.get("/files")
async def list_files(db: AsyncSession = Depends(get_db)) -> List[KBFileOut]:
    rs = await db.execute(select(KBFile).order_by(KBFile.created_at.desc()))
    items = rs.scalars().all()
    return [
        KBFileOut(
            id=item.id,
            name=item.filename,
            size=item.size,
            mime=item.mime_type,
            created_at=item.created_at,
        )
        for item in items
    ]
