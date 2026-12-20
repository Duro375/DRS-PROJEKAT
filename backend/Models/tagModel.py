import enum
from decimal import Decimal
from typing import Optional

from sqlalchemy import Enum, ForeignKey, Identity, Integer, Numeric, SmallInteger, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from Models.userModel import Base

class Tag(Base):
    __tablename__ = "tags"

    id: Mapped[int] = mapped_column(Integer, Identity(always=True), primary_key=True)
    name: Mapped[str] = mapped_column(String(50), unique=True)

    def __repr__(self) -> str:
        return f"<Tag id={self.id} name={self.name!r}>"