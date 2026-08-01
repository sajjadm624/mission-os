from fastapi import APIRouter

from app.core.database import engine

router = APIRouter()


@router.get("/health", tags=["system"])
async def health() -> dict:
    db_ok = False
    try:
        async with engine.connect() as conn:
            await conn.execute(__import__("sqlalchemy").text("SELECT 1"))
        db_ok = True
    except Exception:
        pass

    return {
        "status": "ok" if db_ok else "degraded",
        "version": "0.1.0",
        "services": {
            "database": "ok" if db_ok else "unavailable",
        },
    }
