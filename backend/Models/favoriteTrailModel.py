from sqlalchemy import ForeignKey, Integer
from sqlalchemy.orm import Mapped, mapped_column

from Models.userModel import Base


class FavoriteTrail(Base):
    __tablename__ = "favorite_trails"

    user_id: Mapped[int] = mapped_column(Integer, ForeignKey("users.id", ondelete="CASCADE"), primary_key=True)
    trail_id: Mapped[int] = mapped_column(Integer, ForeignKey("trails.id", ondelete="CASCADE"), primary_key=True)

    def __repr__(self) -> str:
        return f"<FavoriteTrail user_id={self.user_id} trail_id={self.trail_id}>"