import json

import structlog
from fastapi import APIRouter, BackgroundTasks, Depends
from fastapi.responses import StreamingResponse
from sqlalchemy.ext.asyncio import AsyncSession

import app.core.database as db_module
from app.core.database import get_session
from app.core.mission_controller import MissionController
from app.domain.models import ChatRequest
from app.repositories.conversation_repo import ConversationRepository
from app.services.llm_service import LLMService

router = APIRouter(prefix="/chat", tags=["chat"])
log = structlog.get_logger()

_repo = ConversationRepository()
_llm = LLMService()
_mission = MissionController()


@router.post("/stream")
async def chat_stream(
    request: ChatRequest,
    background_tasks: BackgroundTasks,
    session: AsyncSession = Depends(get_session),
) -> StreamingResponse:
    # Create or load conversation
    if request.conversation_id:
        conv = await _repo.get(session, request.conversation_id)
        if conv is None:
            return StreamingResponse(
                iter([f"data: {json.dumps({'type': 'error', 'content': 'Conversation not found'})}\n\n"]),
                media_type="text/event-stream",
            )
    else:
        title = request.message[:60] + ("…" if len(request.message) > 60 else "")
        conv = await _repo.create(session, title=title, agent=request.agent)

    await _repo.add_message(session, conv.id, "user", request.message)

    history = await _repo.get_messages(session, conv.id)

    # Build mission-aware system prompt (reads latest state + semantic search)
    system_prompt = await _mission.build_system_prompt(request.message)

    llm_messages = [
        {"role": "system", "content": system_prompt},
        # Conversation history: user and assistant turns only (system is always rebuilt fresh)
        *[
            {"role": m.role, "content": m.content}
            for m in history
            if m.role in ("user", "assistant")
        ],
    ]

    conv_id = conv.id
    full_response: list[str] = []

    async def save_assistant_response(content: str) -> None:
        async with db_module.AsyncSessionFactory() as db:
            await _repo.add_message(db, conv_id, "assistant", content)

    async def event_stream():
        yield f"data: {json.dumps({'type': 'conversation_id', 'conversation_id': str(conv_id)})}\n\n"

        async for token in _llm.stream_chat(llm_messages):
            full_response.append(token)
            yield f"data: {json.dumps({'type': 'token', 'content': token})}\n\n"

        background_tasks.add_task(save_assistant_response, "".join(full_response))
        yield f"data: {json.dumps({'type': 'done'})}\n\n"

    log.info("chat.stream.start", conv_id=str(conv_id))
    return StreamingResponse(
        event_stream(),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )
