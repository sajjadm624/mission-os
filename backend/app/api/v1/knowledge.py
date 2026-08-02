from fastapi import APIRouter, BackgroundTasks, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_session
from app.repositories.knowledge_repo import KnowledgeRepository
from app.services.knowledge_service import KnowledgeService

router = APIRouter(prefix="/knowledge", tags=["knowledge"])
_svc = KnowledgeService()
_repo = KnowledgeRepository()


@router.post("/index")
async def index_knowledge(
    background_tasks: BackgroundTasks,
    force: bool = False,
) -> dict:
    """Trigger a (re-)index of all markdown files. Skips unchanged files unless force=true."""
    background_tasks.add_task(_svc.index_all, force)
    return {"status": "indexing_started", "force": force}


@router.get("/status")
async def knowledge_status(session: AsyncSession = Depends(get_session)) -> dict:
    return await _repo.status(session)


@router.get("/search")
async def search_knowledge(
    q: str = Query(..., min_length=1, description="Natural language query"),
    limit: int = Query(5, ge=1, le=20),
) -> list[dict]:
    return await _svc.search(q, limit)
