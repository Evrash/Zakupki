from __future__ import annotations

from typing import AsyncGenerator
from fastapi import Request, Depends
from sqlalchemy.ext.asyncio import (
    AsyncSession,
    create_async_engine,
    AsyncEngine,
    async_sessionmaker
)

class DatabaseHelper:
    def __init__(self, db_url:str, *, echo:bool = False) -> None:
        self.engine = create_async_engine(
            url=db_url,
            echo=echo,
            pool_size=10,
            pool_pre_ping=True,
            max_overflow=20,
            pool_recycle=1800,
        )

        self.session_factory: async_sessionmaker[AsyncSession] = async_sessionmaker(
            bind=self.engine,
            autoflush=False,
            expire_on_commit=False,
        )
    async def close(self) -> None:
        await self.engine.dispose()

    async def session(self) -> AsyncGenerator[AsyncSession, None]:
        async with self.session_factory() as session:
            try:
                yield session
            except Exception as e:
                await session.rollback()
                raise

def get_bd_helper(request:Request) -> DatabaseHelper:
    return request.app.state.db_helper

async def get_session(
        db:DatabaseHelper = Depends(get_bd_helper)
) -> AsyncGenerator[AsyncSession, None]:
    async for session in db.session():
        yield session
