import sqlalchemy
from fastapi import APIRouter

import app.core.database as db_module

router = APIRouter()


@router.get("/health", tags=["system"])
async def health() -> dict:
    db_ok = False
    try:
        # Access engine through module to get the value set during lifespan, not the import-time None
        async with db_module.engine.connect() as conn:
            await conn.execute(sqlalchemy.text("SELECT 1"))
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
