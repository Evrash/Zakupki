from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from models.database import DatabaseHelper, get_session
from . import crud
from .schemas import ManufacturerCreate, ManufacturerRead, ManufacturerUpdate, ManufacturerList

router = APIRouter(tags=["Manufacturer"])

@router.post("/", response_model=ManufacturerRead, status_code=status.HTTP_201_CREATED)
async def create_manufacturer(
        payload: ManufacturerCreate,
        db: AsyncSession = Depends(get_session)
) -> ManufacturerRead:
    try:
        manufacturer = await crud.create_manufacturer(
            db,
            name=payload.name,
            short_name=payload.short_name,
        )
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(e)) from e

    await db.commit()
    return ManufacturerRead.model_validate(manufacturer)

@router.get("/", response_model=ManufacturerList, status_code=status.HTTP_200_OK)
async def list_manufacturers(
        skip: int = Query(0, ge=0),
        limit: int = Query(100, ge=1, le=400),
        db: AsyncSession = Depends(get_session),
) -> ManufacturerList:
    items = await crud.list_manufacturers(db, skip=skip, limit=limit)
    return ManufacturerList(items=[ManufacturerRead.model_validate(dep) for dep in items], total=len(items))

@router.get("/{manufacturer_id}", response_model=ManufacturerRead)
async def get_manufacturer(
        manufacturer_id: int,
        db: AsyncSession = Depends(get_session),
) -> ManufacturerRead:
    manufacturer = await crud.get_manufacturer(db, manufacturer_id)
    if manufacturer is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Manufacturer not found")
    return ManufacturerRead.model_validate(manufacturer)

@router.patch("/{manufacturer_id}", response_model=ManufacturerRead)
async def update_manufacturer(
        manufacturer_id: int,
        payload: ManufacturerUpdate,
        db: AsyncSession = Depends(get_session),
) -> ManufacturerRead:
    try:
        manufacturer = await crud.update_manufacturer(db, manufacturer_id, **payload.model_dump())
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(e)) from e

    if manufacturer is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Manufacturer not found")

    await db.commit()
    return ManufacturerRead.model_validate(manufacturer)

@router.delete("/{department_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_department(
        manufacturer_id: int,
        db: AsyncSession = Depends(get_session),
) -> None:
    deleted = await crud.delete_manufacturer(db, manufacturer_id)
    if not deleted:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Manufacturer not found")
    await db.commit()