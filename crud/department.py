from __future__ import annotations

from typing import Sequence

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from models import Department, DepartmentType

async def get_department(db: AsyncSession, department_id: int) -> Department | None:
    return await db.get(Department, department_id)

async def get_department_by_name(db: AsyncSession, department_name: str) -> Department | None:
    stmt = select(Department).where(Department.name == department_name)
    return (await db.execute(stmt)).scalars().one_or_none()

async def list_departments(
        db: AsyncSession,
        skip: int = 0,
        limit: int = 100,
        dep_type: DepartmentType | None = None
) -> Sequence[Department]:
    stmt = select(Department).order_by(Department.name)
    if dep_type is not None:
        stmt = stmt.where(Department.dep_type == dep_type)
    stmt = stmt.offset(skip).limit(limit)
    return (await db.execute(stmt)).scalars().all()

async def create_department(
        db: AsyncSession,
        *,
        name: str,
        short_name: str,
        dep_type: DepartmentType
) -> Department:
    department = Department(name=name, short_name=short_name, dep_type=dep_type)
    db.add(department)
    try:
        await db.flush()
    except IntegrityError as e:
        await db.rollback()
        raise ValueError(f"Department {name!r} already exists") from e
    await db.refresh(department)
    return department

async def update_department(
        db: AsyncSession,
        depatment_id: int,
        *,
        name: str | None,
        short_name: str | None,
        dep_type: DepartmentType | None
) -> Department | None:
    department = await db.get(Department, depatment_id)
    if department is None:
        return None

    if name is not None:
        department.name = name
    if short_name is not None:
        department.short_name = short_name
    if dep_type is not None:
        department.dep_type = dep_type

    try:
        await db.flush()
    except IntegrityError as e:
        await db.rollback()
        raise ValueError(f"Department {name!r} already exists") from e

    await db.refresh(department)
    return department

async def delete_department(db: AsyncSession, depatment_id: int) -> bool:
    department = await db.get(Department, depatment_id)
    if department is None:
        return False
    await db.delete(department)
    await db.flush()
    return True

