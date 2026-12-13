from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from models.database import DatabaseHelper, get_session
from . import crud
from .schemas import DepartmentCreate, DepartmentRead, DepartmentUpdate, DepartmentList, DepartmentType

router = APIRouter(tags=["Department"])

@router.post("/", response_model=DepartmentRead, status_code=status.HTTP_201_CREATED)
async def create_department(
        payload: DepartmentCreate,
        db: AsyncSession = Depends(get_session)
) -> DepartmentRead:
    try:
        department = await crud.create_department(
            db,
            name=payload.name,
            short_name=payload.short_name,
            dep_type=payload.dep_type,
        )
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(e)) from e

    await db.commit()
    return DepartmentRead.model_validate(department)

@router.get("/", response_model=DepartmentList, status_code=status.HTTP_200_OK)
async def list_departments(
        dep_type: DepartmentType | None = Query(None),
        skip: int = Query(0, ge=0),
        limit: int = Query(100, ge=1, le=400),
        db: AsyncSession = Depends(get_session),
) -> DepartmentList:
    items = await crud.list_departments(db, skip=skip, limit=limit, dep_type=dep_type)
    return DepartmentList(items=[DepartmentRead.model_validate(dep) for dep in items], total=len(items))

@router.get("/{department_id}", response_model=DepartmentRead)
async def get_department(
        department_id: int,
        db: AsyncSession = Depends(get_session),
) -> DepartmentRead:
    department = await crud.get_department(db, department_id)
    if department is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Department not found")
    return DepartmentRead.model_validate(department)

@router.patch("/{department_id}", response_model=DepartmentRead)
async def update_department(
        department_id: int,
        payload: DepartmentUpdate,
        db: AsyncSession = Depends(get_session),
) -> DepartmentRead:
    try:
        department = await crud.update_department(db, department_id, **payload.model_dump())
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(e)) from e

    if department is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Department not found")

    await db.commit()
    return DepartmentRead.model_validate(department)

@router.delete("/{department_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_department(
        department_id: int,
        db: AsyncSession = Depends(get_session),
) -> None:
    deleted = await crud.delete_department(db, department_id)
    if not deleted:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Department not found")
    await db.commit()