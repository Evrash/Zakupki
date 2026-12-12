from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

class ManufacturerBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=1000)
    short_name: str = Field(..., min_length=1, max_length=255)

class ManufacturerCreate(ManufacturerBase):
    """POST"""
    model_config = ConfigDict(str_strip_whitespace=True)

class ManufacturerUpdate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    name: str | None = Field(..., min_length=1, max_length=1000)
    short_name: str | None = Field(..., min_length=1, max_length=255)

class ManufacturerRead(ManufacturerBase):
    """GET"""
    model_config = ConfigDict(from_attributes=True)
    id: int
    created_at: datetime
    updated_at: datetime

class ManufacturerList(BaseModel):
    items: list[ManufacturerRead]
    total: int
