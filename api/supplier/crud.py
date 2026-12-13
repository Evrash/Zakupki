from __future__ import annotations

from typing import Sequence

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from models import Supplier

async def get_supplier(db: AsyncSession, supplier_id: int) -> Supplier | None:
    return await db.get(Supplier, supplier_id)

async def get_supplier_by_name(db: AsyncSession, supplier_name: str) -> Supplier | None:
    stmt = select(Supplier).where(Supplier.name == supplier_name)
    return (await db.execute(stmt)).scalars().one_or_none()

async def get_supplier_by_inn(db: AsyncSession, supplier_inn: str) -> Supplier | None:
    stmt = select(Supplier).where(Supplier.inn == supplier_inn)
    return (await db.execute(stmt)).scalars().one_or_none()

async def list_suppliers(
        db: AsyncSession,
        skip: int = 0,
        limit: int = 100,
        inn: str | None = None,
) -> Sequence[Supplier]:
    stmt = select(Supplier).order_by(Supplier.name)
    if inn:
        stmt = stmt.where(Supplier.inn.like(f"%{inn}%"))
    stmt = stmt.offset(skip).limit(limit)
    return (await db.execute(stmt)).scalars().all()

async def create_supplier(
        db: AsyncSession,
        *,
        name: str,
        short_name: str,
        inn:str
) -> Supplier:
    supplier = Supplier(name=name, short_name=short_name, inn=inn)
    db.add(supplier)
    try:
        await db.flush()
    except IntegrityError as e:
        await db.rollback()
        raise ValueError(f"Supplier {name!r} already exists") from e
    await db.refresh(supplier)
    return supplier

async def update_supplier(
        db: AsyncSession,
        supplier_id: int,
        *,
        name: str | None,
        short_name: str | None,
        inn:str
) -> Supplier | None:
    supplier = await db.get(Supplier, supplier_id)
    if supplier is None:
        return None

    if name:
        supplier.name = name
    if short_name:
        supplier.short_name = short_name
    if inn:
        supplier.inn = inn

    try:
        await db.flush()
    except IntegrityError as e:
        await db.rollback()
        raise ValueError(f"Supplier {name!r} already exists") from e

    await db.refresh(supplier)
    return supplier

async def delete_supplier(db: AsyncSession, supplier_id: int) -> bool:
    supplier = await db.get(Supplier, supplier_id)
    if supplier is None:
        return False
    await db.delete(supplier)
    await db.flush()
    return True

