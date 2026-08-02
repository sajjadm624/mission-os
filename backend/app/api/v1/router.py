from fastapi import APIRouter

from app.api.v1.chat import router as chat_router
from app.api.v1.conversations import router as conversations_router
from app.api.v1.health import router as health_router
from app.api.v1.knowledge import router as knowledge_router

router = APIRouter()
router.include_router(health_router)
router.include_router(chat_router)
router.include_router(conversations_router)
router.include_router(knowledge_router)
