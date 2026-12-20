from decimal import Decimal

from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from Models.favoriteTrailModel import FavoriteTrail
from Models.result import Result, ResultType

class FavoriteTrailRepository:
    def __init__(self, db: Session):
        self.db = db
    
    def insert_trail(self, user_id: int, trail_id: int) -> Result[FavoriteTrail | None]:
        favorite = FavoriteTrail()
        favorite.user_id = user_id
        favorite.trail_id = trail_id
        self.db.add(favorite)

        try:
            self.db.commit()
        except IntegrityError:
            self.db.rollback()
            return Result[None](ResultType.failed, "Invalid favorite trail data", None)

        self.db.refresh(favorite)
        return Result[FavoriteTrail](ResultType.success, "Created new favorite trail", favorite)

    def get_favorite_trails(self, user_id: int) -> list[FavoriteTrail]:
        return list(self.db.scalars(select(FavoriteTrail).where(FavoriteTrail.user_id == user_id)).all())

    # kljuc je par (user_id, trail_id); vraca False ako staza nije bila u omiljenim
    def delete_trail(self, user_id: int, trail_id: int) -> bool:
        favorite = self.db.get(FavoriteTrail, (user_id, trail_id))
        if not favorite:
            return False
        self.db.delete(favorite)
        self.db.commit()
        return True
