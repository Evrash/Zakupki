from contextlib import asynccontextmanager

import uvicorn
from fastapi import FastAPI, Depends, HTTPException, Query, status
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from models.database import DatabaseHelper, get_session
from crud import department as crud_department
from schemas.department import DepartmentCreate, DepartmentRead, DepartmentUpdate, DepartmentList
from models import DepartmentType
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

@app.post("/departments", response_model=DepartmentRead, status_code=status.HTTP_201_CREATED)
async def create_department(
        payload: DepartmentCreate,
        db: AsyncSession = Depends(get_session)
) -> DepartmentRead:
    try:
        department = await crud_department.create_department(
            db,
            name=payload.name,
            short_name=payload.short_name,
            dep_type=payload.dep_type,
        )
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(e)) from e

    await db.commit()
    return DepartmentRead.model_validate(department)

@app.get("/departments", response_model=DepartmentList, status_code=status.HTTP_200_OK)
async def list_departments(
        dep_type: DepartmentType | None = Query(None),
        skip: int = Query(0, ge=0),
        limit: int = Query(100, ge=1, le=400),
        db: AsyncSession = Depends(get_session),
) -> DepartmentList:
    items = await crud_department.list_departments(db, skip=skip, limit=limit, dep_type=dep_type)
    return DepartmentList(items=[DepartmentRead.model_validate(dep) for dep in items], total=len(items))

@app.get("/departments/{department_id}", response_model=DepartmentRead)
async def get_department(
        department_id: int,
        db: AsyncSession = Depends(get_session),
) -> DepartmentRead:
    department = await crud_department.get_department(db, department_id)
    if department is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Department not found")
    return DepartmentRead.model_validate(department)

@app.patch("/departments/{department_id}", response_model=DepartmentRead)
async def update_department(
        department_id: int,
        payload: DepartmentUpdate,
        db: AsyncSession = Depends(get_session),
) -> DepartmentRead:
    try:
        department = await crud_department.update_department(db, department_id, **payload.model_dump())
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(e)) from e

    if department is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Department not found")

    await db.commit()
    return DepartmentRead.model_validate(department)

@app.delete("/departments/{department_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_department(
        department_id: int,
        db: AsyncSession = Depends(get_session),
) -> None:
    deleted = await crud_department.delete_department(db, department_id)
    if not deleted:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Department not found")
    await db.commit()


if __name__ == "__main__":
    uvicorn.run(app,  port=19000)