from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from models import DepartmentType

class DepartmentBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=1000)
    short_name: str = Field(..., min_length=1, max_length=255)
    dep_type: DepartmentType

class DepartmentCreate(DepartmentBase):
    """POST"""
    model_config = ConfigDict(str_strip_whitespace=True)

class DepartmentUpdate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    name: str | None = Field(..., min_length=1, max_length=1000)
    short_name: str | None = Field(..., min_length=1, max_length=255)
    dep_type: DepartmentType | None = None

class DepartmentRead(DepartmentBase):
    """GET"""
    model_config = ConfigDict(from_attributes=True)
    id: int
    created_at: datetime
    updated_at: datetime

class DepartmentList(BaseModel):
    items: list[DepartmentRead]
    total: int
