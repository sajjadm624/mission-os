from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_session
from app.domain.models import Conversation, Message
from app.repositories.conversation_repo import ConversationRepository

router = APIRouter(prefix="/conversations", tags=["conversations"])
_repo = ConversationRepository()


@router.get("", response_model=list[Conversation])
async def list_conversations(session: AsyncSession = Depends(get_session)) -> list[Conversation]:
    return await _repo.get_all(session)


@router.get("/{conv_id}/messages", response_model=list[Message])
async def get_messages(
    conv_id: UUID, session: AsyncSession = Depends(get_session)
) -> list[Message]:
    conv = await _repo.get(session, conv_id)
    if conv is None:
        raise HTTPException(status_code=404, detail="Conversation not found")
    return await _repo.get_messages(session, conv_id)


@router.delete("/{conv_id}", status_code=204)
async def delete_conversation(
    conv_id: UUID, session: AsyncSession = Depends(get_session)
) -> None:
    conv = await _repo.get(session, conv_id)
    if conv is None:
        raise HTTPException(status_code=404, detail="Conversation not found")
    await _repo.delete(session, conv_id)
