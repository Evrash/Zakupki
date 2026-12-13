from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

class SupplierBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=1000)
    short_name: str = Field(..., min_length=1, max_length=255)
    inn:str = Field(..., min_length=12, max_length=14)

class SupplierCreate(SupplierBase):
    """POST"""
    model_config = ConfigDict(str_strip_whitespace=True)

class SupplierUpdate(SupplierCreate):
    pass

class SupplierRead(SupplierBase):
    """GET"""
    model_config = ConfigDict(from_attributes=True)
    id: int
    created_at: datetime
    updated_at: datetime

class SupplierList(BaseModel):
    items: list[SupplierRead]
    total: int
