from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from models.database import DatabaseHelper, get_session
from . import crud
from .schemas import SupplierCreate, SupplierRead, SupplierUpdate, SupplierList

router = APIRouter(tags=["Supplier"])

@router.post("/", response_model=SupplierRead, status_code=status.HTTP_201_CREATED)
async def create_supplier(
        payload: SupplierCreate,
        db: AsyncSession = Depends(get_session)
) -> SupplierRead:
    try:
        supplier = await crud.create_supplier(
            db,
            name=payload.name,
            short_name=payload.short_name,
            inn=payload.inn,
        )
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(e)) from e

    await db.commit()
    return SupplierRead.model_validate(supplier)

@router.get("/", response_model=SupplierList, status_code=status.HTTP_200_OK)
async def list_suppliers(
        inn: str | None = Query(None, ge=12, le=14),
        skip: int = Query(0, ge=0),
        limit: int = Query(100, ge=1, le=400),
        db: AsyncSession = Depends(get_session),
) -> SupplierList:
    items = await crud.list_suppliers(db, skip=skip, limit=limit, inn=inn)
    return SupplierList(items=[SupplierRead.model_validate(_) for _ in items], total=len(items))

@router.get("/{supplier_id}", response_model=SupplierRead)
async def get_supplier(
        supplier_id: int,
        db: AsyncSession = Depends(get_session),
) -> SupplierRead:
    supplier = await crud.get_supplier(db, supplier_id)
    if supplier is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Supplier not found")
    return SupplierRead.model_validate(supplier)

@router.patch("/{supplier_id}", response_model=SupplierRead)
async def update_supplier(
        supplier_id: int,
        payload: SupplierUpdate,
        db: AsyncSession = Depends(get_session),
) -> SupplierRead:
    try:
        supplier = await crud.update_supplier(db, supplier_id, **payload.model_dump())
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(e)) from e

    if supplier is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Supplier not found")

    await db.commit()
    return SupplierRead.model_validate(supplier)

@router.delete("/{supplier_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_supplier(
        supplier_id: int,
        db: AsyncSession = Depends(get_session),
) -> None:
    deleted = await crud.delete_supplier(db, supplier_id)
    if not deleted:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Supplier not found")
    await db.commit()