from __future__ import annotations

import uuid
from datetime import datetime
from typing import AsyncIterator, List

from fastapi import APIRouter, Depends
from fastapi.responses import StreamingResponse
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.sse import sse
from app.db.models import Conversation, Message
from app.db.session import get_db
from app.schemas.chat import ChatRequest
from app.services.agent_service import AgentService

router = APIRouter(prefix="/chat", tags=["chat"])
agent = AgentService()


@router.post("/stream")
async def chat_stream(req: ChatRequest, db: AsyncSession = Depends(get_db)):
    async def gen() -> AsyncIterator[str]:
        conv_id = req.conversation_id or str(uuid.uuid4())

        # Ensure conversation exists
        rs = await db.execute(select(Conversation).where(Conversation.id == conv_id))
        conv = rs.scalar_one_or_none()
        if conv is None:
            conv = Conversation(id=conv_id, title="New Conversation")
            db.add(conv)
            await db.commit()
            await db.refresh(conv)

        # Load history
        rs_hist = await db.execute(
            select(Message)
            .where(Message.conversation_id == conv_id)
            .order_by(Message.created_at.asc())
        )
        all_msgs = rs_hist.scalars().all()
        hist_tail = all_msgs[-30:]

        history = [
            {"role": m.role, "content": m.content}
            for m in hist_tail
            if m.role in ("user", "assistant")
        ]

        # Persist user message
        conv.updated_at = datetime.utcnow()
        db.add(Message(conversation_id=conv_id, role="user", content=req.message))
        await db.commit()

        try:
            async for evt in agent.stream_chat(
                db=db,
                conversation_id=conv_id,
                user_message=req.message,
                history=history,
                attached_file_ids=req.attached_file_ids,
                temperature=req.settings.temperature,
                max_steps=req.settings.max_steps,
            ):
                yield sse(evt["event"], evt["data"])
        except Exception as exc:
            yield sse("error", {"message": str(exc)})
        finally:
            yield sse("done", {})

    return StreamingResponse(gen(), media_type="text/event-stream")
