from __future__ import annotations

from typing import Sequence

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from models import Manufacturer

async def get_manufacturer(db: AsyncSession, manufacturer_id: int) -> Manufacturer | None:
    return await db.get(Manufacturer, manufacturer_id)

async def get_manufacturer_by_name(db: AsyncSession, manufacturer_name: str) -> Manufacturer | None:
    stmt = select(Manufacturer).where(Manufacturer.name == manufacturer_name)
    return (await db.execute(stmt)).scalars().one_or_none()

async def list_manufacturers(
        db: AsyncSession,
        skip: int = 0,
        limit: int = 100,
) -> Sequence[Manufacturer]:
    stmt = select(Manufacturer).order_by(Manufacturer.name)
    stmt = stmt.offset(skip).limit(limit)
    return (await db.execute(stmt)).scalars().all()

async def create_manufacturer(
        db: AsyncSession,
        *,
        name: str,
        short_name: str
) -> Manufacturer:
    manufacturer = Manufacturer(name=name, short_name=short_name)
    db.add(manufacturer)
    try:
        await db.flush()
    except IntegrityError as e:
        await db.rollback()
        raise ValueError(f"Manufacturer {name!r} already exists") from e
    await db.refresh(manufacturer)
    return manufacturer

async def update_manufacturer(
        db: AsyncSession,
        manufacturer_id: int,
        *,
        name: str | None,
        short_name: str | None
) -> Manufacturer | None:
    manufacturer = await db.get(Manufacturer, manufacturer_id)
    if manufacturer is None:
        return None

    if name is not None:
        manufacturer.name = name
    if short_name is not None:
        manufacturer.short_name = short_name

    try:
        await db.flush()
    except IntegrityError as e:
        await db.rollback()
        raise ValueError(f"Manufacturer {name!r} already exists") from e

    await db.refresh(manufacturer)
    return manufacturer

async def delete_manufacturer(db: AsyncSession, manufacturer_id: int) -> bool:
    manufacturer = await db.get(Manufacturer, manufacturer_id)
    if manufacturer is None:
        return False
    await db.delete(manufacturer)
    await db.flush()
    return True

