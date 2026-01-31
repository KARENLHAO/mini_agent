from __future__ import annotations

import uuid
from typing import Any, Dict, List, Optional

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models import Conversation
from app.db.session import get_db

router = APIRouter(prefix="/conversations", tags=["conversations"])


class RenameBody(BaseModel):
    title: str


class CreateBody(BaseModel):
    title: Optional[str] = None


@router.get("")
async def list_conversations(
    db: AsyncSession = Depends(get_db),
) -> List[Dict[str, Any]]:
    rs = await db.execute(select(Conversation).order_by(Conversation.updated_at.desc()))
    items = rs.scalars().all()
    return [
        {
            "id": c.id,
            "title": c.title,
            "created_at": c.created_at,
            "updated_at": c.updated_at,
        }
        for c in items
    ]


@router.post("")
async def create_conversation(
    body: CreateBody | None = None, db: AsyncSession = Depends(get_db)
) -> Dict[str, Any]:
    cid = str(uuid.uuid4())
    title = body.title if body and body.title else "New Conversation"
    conv = Conversation(id=cid, title=title)
    db.add(conv)
    await db.commit()
    await db.refresh(conv)
    return {"id": conv.id, "title": conv.title}


@router.patch("/{conversation_id}")
async def rename_conversation(
    conversation_id: str, body: RenameBody, db: AsyncSession = Depends(get_db)
) -> Dict[str, Any]:
    rs = await db.execute(
        select(Conversation).where(Conversation.id == conversation_id)
    )
    conv = rs.scalar_one_or_none()
    if conv is None:
        raise HTTPException(status_code=404, detail="Conversation not found")

    conv.title = body.title
    await db.commit()
    await db.refresh(conv)
    return {"id": conv.id, "title": conv.title}


@router.delete("/{conversation_id}")
async def delete_conversation(
    conversation_id: str, db: AsyncSession = Depends(get_db)
) -> Dict[str, Any]:
    rs = await db.execute(
        select(Conversation).where(Conversation.id == conversation_id)
    )
    conv = rs.scalar_one_or_none()
    if conv is None:
        raise HTTPException(status_code=404, detail="Conversation not found")

    await db.delete(conv)
    await db.commit()
    return {"deleted": True, "id": conversation_id}
