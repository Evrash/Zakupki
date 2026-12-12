from __future__ import annotations
import enum
from datetime import datetime, UTC
from decimal import Decimal
from typing import Optional, List

from sqlalchemy import (Integer, DateTime, func, String, Boolean, Text, ForeignKey,
                        UniqueConstraint, CheckConstraint, Index, Numeric,
                        Enum as SAEnum)
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship, validates
from sqlalchemy_utils import LtreeType, Ltree


class Base(DeclarativeBase):
    __abstract__ = True

    id: Mapped[int] = mapped_column(Integer, primary_key=True,
                                    sort_order=-10, autoincrement=True)

class CreateDateMixin(object):
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True),
                                                 server_default=func.now(),
                                                 sort_order=10)


class UpdateDateMixin(object):
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True),
                                                 server_default=func.now(),
                                                 onupdate=func.now(),
                                                 sort_order=11)


class InvoiceStatus(str, enum.Enum):
    DRAFT = "draft"
    DONE = "done"
    CANCELED = "canceled"
    ORDER = "order"


class MovementType(str, enum.Enum):
    ISSUE_TO_WAREHOUSE = "issue_to_warehouse"
    ISSUE_TO_DEPARTMENT = "issue_to_department"
    WRITE_OFF_WAREHOUSE = "write_off_warehouse"
    WRITE_OFF_DEPARTMENT = "write_off_department"
    WRITE_OFF_BRANCH = "write_off_branch"

class DepartmentType(str, enum.Enum):
    WAREHOUSE = "warehouse"
    INTERNAL_DEP = "internal_dep"
    BRANCH  = "branch"
    WRITE_OFF = "write_off"


class User(Base, CreateDateMixin, UpdateDateMixin):
    __tablename__ = "users"

    login: Mapped[str] = mapped_column(String(255), unique=True, nullable=False)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    surname: Mapped[str] = mapped_column(String(255), nullable=False)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    patronymic: Mapped[str] = mapped_column(String(255), nullable=False)

    is_admin: Mapped[bool] = mapped_column(Boolean, default=False, server_default="false")
    # Приёмка на склад
    can_receive: Mapped[bool] = mapped_column(Boolean, default=False, server_default="false")
    # Списание в подразделение
    can_write_off_to_dep: Mapped[bool] = mapped_column(Boolean, default=False, server_default="false")
    # Списание в расход
    can_write_to_expense: Mapped[bool] = mapped_column(Boolean, default=False, server_default="false")

    departments: Mapped[List["UserDepartment"]] = relationship(back_populates="user")
    invoices: Mapped[List["Invoice"]] = relationship(back_populates="user")

class Department(Base, CreateDateMixin, UpdateDateMixin):
    __tablename__ = "departments"

    name: Mapped[str] = mapped_column(Text, nullable=False)
    short_name: Mapped[str] = mapped_column(String(255), nullable=False)
    dep_type: Mapped[DepartmentType] = mapped_column(SAEnum(DepartmentType), nullable=False)

    users: Mapped[List["UserDepartment"]] = relationship(back_populates="department")

    __table_args__ = (UniqueConstraint("name", name="uq_department_name"),)


class UserDepartment(Base, CreateDateMixin, UpdateDateMixin):
    __tablename__ = "user_departments"

    user_id: Mapped[int] = mapped_column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    department_id: Mapped[int] = mapped_column(Integer, ForeignKey("departments.id", ondelete="CASCADE"), nullable=False)
    user: Mapped["User"] = relationship(back_populates="departments")
    department: Mapped["Department"] = relationship(back_populates="users")

    __table_args__ = (UniqueConstraint("user_id", "department_id"),)


class MeasureUnit(Base):
    __tablename__ = "measure_units"

    name: Mapped[str] = mapped_column(String(100), nullable=False)
    short_name: Mapped[str] = mapped_column(String(20), nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, server_default="true")


class Category(Base, CreateDateMixin, UpdateDateMixin):
    __tablename__ = "categories"

    name: Mapped[str] = mapped_column(String(100), nullable=False)
    path: Mapped[Ltree] = mapped_column(LtreeType, nullable=False)
    sort: Mapped[int] = mapped_column(Integer, nullable=False, default=0, server_default="0")

    __table_args__ = (
        CheckConstraint("sort >= 0", name='ck_category_sort_non_negative'),
        Index("ix_category_path_gist", "path", postgresql_using="gist"),
        UniqueConstraint("path"),
    )

    @property
    def parent_path(self) -> Ltree | None:
        if '.' not in self.path.path:
            return None
        return Ltree(self.path.path.rsplit(".", 1)[0])

    @property
    def depth(self) -> int:
        return self.path.path.count('.')

    @property
    def is_root(self) -> bool:
        return "." not in self.path.path

    @validates("sort")
    def _validate_sort(self, key, value: int) -> int:
        if value < 0:
            raise ValueError(f"Sort value must be >= 0")
        return value

    items: Mapped[List["Item"]] = relationship(back_populates="category")


class Item(Base, CreateDateMixin, UpdateDateMixin):
    __tablename__ = "items"

    name: Mapped[str] = mapped_column(Text, nullable=False)
    category_id: Mapped[int] = mapped_column(Integer, ForeignKey("categories.id", ondelete="CASCADE"),
                                             nullable=False)
    measure_unit_id: Mapped[int] = mapped_column(Integer, ForeignKey("measure_units.id", ondelete="CASCADE"),
                                                 nullable=False)
    preferred_measure_unit_id: Mapped[int] = mapped_column(Integer,
                                                           ForeignKey("measure_units.id", ondelete="CASCADE"),
                                                           nullable=True)
    transform_ratio: Mapped[Decimal] = mapped_column(Numeric(10, 6), nullable=True)

    is_active: Mapped[bool] = mapped_column(Boolean, default=True, server_default="true")

    category: Mapped["Category"] = relationship("Category", back_populates="items")
    measure_unit: Mapped["MeasureUnit"] = relationship(foreign_keys=[measure_unit_id])
    preferred_measure_unit: Mapped["MeasureUnit"] = relationship(foreign_keys=[preferred_measure_unit_id])
    invoice_items: Mapped[List["InvoiceItem"]] = relationship(back_populates="item")


class Source(Base, CreateDateMixin, UpdateDateMixin):
    __tablename__ = "sources"

    name: Mapped[str] = mapped_column(String(100), nullable=False, unique=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, server_default="true")

    invoices: Mapped[List["Invoice"]] = relationship(back_populates="source")


class Supplier(Base, CreateDateMixin, UpdateDateMixin):
    __tablename__ = "suppliers"

    name: Mapped[str] = mapped_column(Text, nullable=False)
    short_name: Mapped[str] = mapped_column(String(150), nullable=False)
    inn: Mapped[str] = mapped_column(String(12), nullable=True, unique=True)

    invoices: Mapped[List["Invoice"]] = relationship(back_populates="supplier")


class Manufacturer(Base, CreateDateMixin, UpdateDateMixin):
    __tablename__ = "manufacturers"

    name: Mapped[str] = mapped_column(Text, nullable=False)
    short_name: Mapped[str] = mapped_column(String(150), nullable=False)

    invoice_items: Mapped[List["InvoiceItem"]] = relationship(back_populates="manufacturer")


class Invoice(Base, CreateDateMixin, UpdateDateMixin):
    __tablename__ = "invoices"
    number: Mapped[str] = mapped_column(String(100), nullable=False)
    date: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    status: Mapped[InvoiceStatus] = mapped_column(SAEnum(InvoiceStatus, name="status", ), nullable=False,
                                                  default=InvoiceStatus.DRAFT)
    movement_type: Mapped[MovementType] = mapped_column(SAEnum(MovementType, name="move_type", ), nullable=False)
    user_id: Mapped[int] = mapped_column(Integer, ForeignKey("users.id"),nullable=False)
    supplier_id: Mapped[int] = mapped_column(Integer, ForeignKey("suppliers.id"),nullable=True)
    in_department_id: Mapped[int] = mapped_column(Integer, ForeignKey("departments.id"), nullable=True)
    out_department_id: Mapped[int] = mapped_column(Integer, ForeignKey("departments.id"), nullable=True)
    source_id: Mapped[int] = mapped_column(Integer, ForeignKey("sources.id"), nullable=True)

    user: Mapped["User"] = relationship(back_populates="invoices")
    supplier: Mapped["Supplier"] = relationship(back_populates="invoices")
    source: Mapped["Source"] = relationship(back_populates="invoices")
    invoice_items: Mapped[List["InvoiceItem"]] = relationship(back_populates="invoice")


class InvoiceItem(Base, CreateDateMixin, UpdateDateMixin):
    __tablename__ = "invoice_items"

    item_id: Mapped[int] = mapped_column(Integer, ForeignKey("items.id"),)
    price: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False)
    quantity: Mapped[int] = mapped_column(Numeric(10, 4), nullable=False)
    total: Mapped[Decimal] = mapped_column(Numeric(10, 4), nullable=False)
    invoice_id: Mapped[int] = mapped_column(Integer, ForeignKey("invoices.id"), nullable=False)
    is_empty: Mapped[bool] = mapped_column(Boolean, default=False, server_default="false")
    part_number: Mapped[str] = mapped_column(String(100), nullable=True)
    cert_number: Mapped[str] = mapped_column(String(100), nullable=True)
    expire_date: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=True)
    manufacturer_id: Mapped[int] = mapped_column(Integer, ForeignKey("manufacturers.id"),nullable=True)

    item: Mapped["Item"] = relationship(back_populates="invoice_items")
    invoice: Mapped["Invoice"] = relationship(back_populates="invoice_items")
    manufacturer: Mapped["Manufacturer"] = relationship(back_populates="invoice_items")

    write_offs: Mapped[list["WriteOffJournal"]] = relationship(
        back_populates="stock",
        foreign_keys="WriteOffJournal.stock_id",
    )

    write_off_entries: Mapped[list["WriteOffJournal"]] = relationship(
        back_populates="write_off_item",
        foreign_keys="WriteOffJournal.write_off_id",
    )


class WriteOffJournal(Base):
    __tablename__ = "write_off_journals"

    stock_id: Mapped[int] = mapped_column(Integer, ForeignKey("invoice_items.id", ondelete="RESTRICT"),
                                          nullable=False)
    write_off_id: Mapped[int] = mapped_column(Integer, ForeignKey("invoice_items.id", ondelete="SET NULL"),
                                              nullable=True)

    stock: Mapped["InvoiceItem"] = relationship(back_populates="write_offs", foreign_keys=[stock_id])
    write_off_item: Mapped["InvoiceItem | None"] = relationship(back_populates="write_off_entries",
                                                                foreign_keys=[write_off_id])


class Stock(Base, CreateDateMixin, UpdateDateMixin):
    __tablename__ = "stocks"

    invoice_item: Mapped["InvoiceItem"] = mapped_column(ForeignKey("invoice_items.id"),nullable=False)
    quantity: Mapped[Decimal] = mapped_column(Numeric(10, 4), nullable=False)
