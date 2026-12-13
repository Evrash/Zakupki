from contextlib import asynccontextmanager

import uvicorn
from fastapi import FastAPI, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from models.database import DatabaseHelper, get_session
from api import router as api_router

@asynccontextmanager
async def lifespan(app: FastAPI):
    db_helper = DatabaseHelper(db_url=settings.db.url, echo=settings.db.echo)
    app.state.db_helper = db_helper
    try:
        yield
    finally:
        await db_helper.close()

app = FastAPI(title="Warehouse", lifespan=lifespan)
app.include_router(api_router, prefix="/api")


if __name__ == "__main__":
    uvicorn.run(app,  port=19000)