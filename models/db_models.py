import enum
from datetime import datetime, UTC
from decimal import Decimal
from typing import Optional, List

from sqlalchemy import Integer, DateTime, func, String, Boolean, Text, ForeignKey, UniqueConstraint
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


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


class MovementType(str, enum.Enum):
    INVOICE = "invoice"
    ISSUE_TO_DEPARTMENT = "issue_to_department"
    RETURN_FROM_DEPARTMENT = "return_from_department"
    WRITE_OFF_WAREHOUSE = "write_off_warehouse"
    WRITE_OFF_DEPARTMENT = "write_off_department"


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

    departments: Mapped[List["UserDepartment"]] = relationship(back_populates="users")

class Department(Base, CreateDateMixin, UpdateDateMixin):
    __tablename__ = "departments"

    name: Mapped[str] = mapped_column(Text, nullable=False)
    short_name: Mapped[str] = mapped_column(String(255), nullable=False)

    users: Mapped[List["UserDepartment"]] = relationship(back_populates="department")

    __table_args__ = (UniqueConstraint("name"),)

class UserDepartment(Base, CreateDateMixin, UpdateDateMixin):
    __tablename__ = "user_departments"

    user_id: Mapped[int] = mapped_column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    department_id: Mapped[int] = mapped_column(Integer, ForeignKey("departments.id", ondelete="CASCADE"), nullable=False)
    user: Mapped["User"] = relationship( back_populates="departments")
    department: Mapped["Department"] = relationship( back_populates="users")

    __table_args__ = (UniqueConstraint("user_id", "department_id"),)