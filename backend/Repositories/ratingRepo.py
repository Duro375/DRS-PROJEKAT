from decimal import Decimal

from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from Models.ratingModel import Rating
from Models.result import Result, ResultType

class RatingRepository:
    def __init__(self, db: Session):
        self.db = db
    
    def insert_trail(self, rating: Rating) -> Result[Rating | None]:
        self.db.add(rating)

        try:
            self.db.commit()
        except IntegrityError:
            self.db.rollback()
            return Result[None](ResultType.failed, "Invalid rating data", None)

        self.db.refresh(rating)
        return Result[Rating](ResultType.success, "Created new rating", rating)

    def get_average(self, trail_id: int) -> Decimal | None:
        return self.db.scalar(select(func.avg(Rating.rating)).where(Rating.trail_id == trail_id))