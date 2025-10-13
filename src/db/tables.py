from datetime import datetime
from typing import Annotated

from sqlalchemy import (
    Boolean,
    DateTime,
    ForeignKey,
    SmallInteger,
    String,
    func,
)
from sqlalchemy import (
    Enum as ColumnEnum,
)
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship

from src.enums import CompanyStatus, Country, Taxation

timestamp = Annotated[
    datetime,
    mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        default=func.now(),
    ),
]
updated_timestamp = Annotated[
    datetime,
    mapped_column(
        DateTime(timezone=True),
        nullable=True,
        default=None,
        onupdate=func.now(),
    ),
]


class Base(DeclarativeBase):
    pass


class User(Base):
    __tablename__ = "users"
    id: Mapped[int] = mapped_column(primary_key=True)
    email: Mapped[str] = mapped_column(String(64), unique=True, nullable=False)
    password: Mapped[str] = mapped_column(String(128), nullable=False)
    telephone: Mapped[str] = mapped_column(
        String(15), unique=True, nullable=False
    )
    is_active: Mapped[bool] = mapped_column(
        Boolean, nullable=False, default=False
    )
    role_id: Mapped[int] = mapped_column(
        ForeignKey("roles.id"),
        nullable=False,
        default=1,
        server_default="1",
    )
    country: Mapped[Country] = mapped_column(
        ColumnEnum(
            Country,
        ),
        nullable=False,
    )
    first_name: Mapped[str] = mapped_column(String(50), nullable=False)
    last_name: Mapped[str] = mapped_column(String(50), nullable=False)
    position: Mapped[str | None] = mapped_column(
        String(50), nullable=True, default=None
    )

    company: Mapped["Company"] = relationship(
        back_populates="user", cascade="all, delete"
    )
    role: Mapped["UserRole"] = relationship(back_populates="users")

    refresh_token: Mapped["RefreshToken"] = relationship(
        back_populates="user", uselist=False, cascade="all, delete"
    )
    created_at: Mapped[timestamp]
    updated_at: Mapped[updated_timestamp]


class Company(Base):
    __tablename__ = "companies"
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(64), doc="Company name")
    status: Mapped[CompanyStatus] = mapped_column(
        default=CompanyStatus.NOT_VERIFIED
    )
    taxation: Mapped[Taxation | None] = mapped_column(
        nullable=True, default=None
    )
    min_order: Mapped[int | None] = mapped_column(
        SmallInteger,
        doc="Min order amount in KG (max 5000)",
        comment="Unit of measurement KG",
        nullable=True,
        default=None,
    )
    terms: Mapped[str | None] = mapped_column(
        String(300),
        doc="Additional sales terms",
        comment="Text describing the conditions of sale",
        nullable=True,
        default=None,
    )
    photo: Mapped[str | None] = mapped_column(
        String(255), doc="Company photo url", nullable=True, default=None
    )
    description: Mapped[str | None] = mapped_column(
        String(300),
        doc="Company description",
        comment="Presentation and long description of the company",
        nullable=True,
        default=None,
    )

    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )

    user: Mapped["User"] = relationship(
        back_populates="company", single_parent=True, cascade="all, delete"
    )
    created_at: Mapped[timestamp]
    updated_at: Mapped[updated_timestamp]


class UserRole(Base):
    __tablename__ = "roles"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(255), nullable=False, unique=True)

    users = relationship("User", back_populates="role")


class RefreshToken(Base):
    __tablename__ = "refresh_tokens"

    id: Mapped[int] = mapped_column(primary_key=True)
    token: Mapped[str] = mapped_column(unique=True, nullable=False)

    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False
    )
    user: Mapped["User"] = relationship(
        back_populates="refresh_token", single_parent=True
    )
    created_at: Mapped[timestamp]
