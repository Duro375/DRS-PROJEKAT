import enum
from datetime import date
from typing import Optional

from sqlalchemy import Date, Enum, Identity, Integer, String
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    pass


class UserRole(str, enum.Enum):
    reader = "reader"
    author = "author"
    admin = "admin"

class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(Integer, Identity(always=True), primary_key=True)
    first_name: Mapped[str] = mapped_column(String(50), nullable=False)
    last_name: Mapped[str] = mapped_column(String(50), nullable=False)
    email: Mapped[str] = mapped_column(String(255), nullable=False, unique=True)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    birth_date: Mapped[Optional[date]] = mapped_column(Date, nullable=True, default=None)
    gender: Mapped[Optional[str]] = mapped_column(String(1), nullable=True, default=None)
    country: Mapped[Optional[str]] = mapped_column(String(100), nullable=True, default=None)
    street: Mapped[Optional[str]] = mapped_column(String(150), nullable=True, default=None)
    street_number: Mapped[Optional[str]] = mapped_column(String(20), nullable=True, default=None)
    image_id: Mapped[Optional[str]] = mapped_column(String(255), nullable=True, default=None)
    role: Mapped[UserRole] = mapped_column(Enum(UserRole, name="user_role"),nullable=False,default=UserRole.reader,server_default=UserRole.reader.value,)

# ovo je sustinski .ToString() metoda, za debug da moze samo da se uradi print(user)
    def __repr__(self) -> str:
        return f"<User id={self.id} email={self.email!r} role={self.role.value}>"