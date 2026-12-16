import asyncio

from collections.abc import AsyncGenerator

from contextlib import asynccontextmanager

from contextvars import ContextVar

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from sqlalchemy.orm import DeclarativeBase

from app.core.config import settings


engine = create_async_engine(url=settings.database_url, echo=False)


AsyncSessionLocal = async_sessionmaker(bind=engine, class_=AsyncSession, expire_on_commit=False)


class Base(DeclarativeBase):
    pass


_current_db: ContextVar[AsyncSession | None] = ContextVar("_current_db", default=None)


@asynccontextmanager
async def db_session() -> AsyncGenerator[AsyncSession, None]:
    async with AsyncSessionLocal() as db:
        db.info["lock"] = asyncio.Lock()
    
        token = _current_db.set(db)
    
        try:
            yield db
    
        finally:
            _current_db.reset(token)


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    async with db_session() as db:
        yield db


def get_current_db() -> AsyncSession:
    db = _current_db.get()
    
    if db is None:
        raise RuntimeError("No active database session in current context.")
    
    return db
