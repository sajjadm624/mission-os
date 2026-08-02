import asyncio
import structlog
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.api.v1.router import router as v1_router
from app.core.database import create_db_pool
from app.services.knowledge_service import KnowledgeService

structlog.configure(
    wrapper_class=structlog.make_filtering_bound_logger(
        __import__("logging").getLevelName(settings.log_level)
    ),
)

log = structlog.get_logger()


@asynccontextmanager
async def lifespan(app: FastAPI):
    log.info("mission_os.startup", llm_model=settings.llm_model)
    await create_db_pool()
    log.info("mission_os.db_pool_ready")
    # Index knowledge base on startup; skips unchanged files automatically
    asyncio.create_task(KnowledgeService().index_all())
    yield
    log.info("mission_os.shutdown")


app = FastAPI(
    title="Mission OS",
    description="Local-first AI Operating System for Operation Australia 2027",
    version="0.1.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(v1_router, prefix="/api/v1")
