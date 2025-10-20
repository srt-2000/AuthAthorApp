"""
User models for authentication and authorization.

This module contains SQLAlchemy models for users and roles,
including the User model and Role enum.
"""

from enum import Enum

from sqlalchemy import String, Enum as SQLEnum, Text
from sqlalchemy.orm import mapped_column, Mapped

from app.database import Base



class Role(str, Enum):
    """User role enumeration for RBAC system."""
    admin = "admin"
    manager = "manager"
    guest = "guest"


class User(Base):
    """User model for authentication and authorization."""
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    email: Mapped[str] = mapped_column(String(255), unique=True, nullable=False)
    password: Mapped[str] = mapped_column(String(255), nullable=False)
    role: Mapped[Role] = mapped_column(SQLEnum(Role), default=Role.guest, nullable=False)
    is_active: Mapped[bool] = mapped_column(default=True, nullable=False)

    def __str__(self):
        return (f"{self.__class__.__name__}(id={self.id}, "
                f"name={self.name!r})"
                f"role={self.role!r})"
                )

    def __repr__(self):
        return str(self)
