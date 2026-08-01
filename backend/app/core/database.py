from sqlalchemy.ext.asyncio import AsyncEngine, AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.orm import DeclarativeBase

from app.config import settings

engine: AsyncEngine | None = None
AsyncSessionFactory: async_sessionmaker[AsyncSession] | None = None


class Base(DeclarativeBase):
    pass


async def create_db_pool() -> None:
    global engine, AsyncSessionFactory
    engine = create_async_engine(
        settings.database_url,
        pool_size=5,
        max_overflow=10,
        echo=settings.log_level == "DEBUG",
    )
    AsyncSessionFactory = async_sessionmaker(engine, expire_on_commit=False)


async def get_session() -> AsyncSession:
    assert AsyncSessionFactory is not None, "DB pool not initialised"
    async with AsyncSessionFactory() as session:
        yield session
