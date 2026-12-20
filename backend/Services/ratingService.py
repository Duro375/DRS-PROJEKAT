from decimal import Decimal

from Models.ratingModel import Rating
from Models.result import Result, ResultType
from Repositories.ratingRepo import RatingRepository
from Repositories.trailRepo import TrailRepository


class RatingService:
    def __init__(self, rating_repo: RatingRepository, trail_repo: TrailRepository):
        self.rating_repo = rating_repo
        self.trail_repo = trail_repo

    def rate_trail(self, user_id: int, trail_id: int, rating: int) -> Result[Rating | None]:
        if rating is None or rating < 1 or rating > 5:
            return Result[None](ResultType.failed, "Rating must be between 1 and 5", None)

        trail = self.trail_repo.get_trail(trail_id)
        if trail is None:
            return Result[None](ResultType.failed, "Trail not found", None)
        if trail.user_id == user_id:
            return Result[None](ResultType.failed, "You can't rate your own trail", None)

        return self.rating_repo.insert_trail(Rating(user_id=user_id, trail_id=trail_id, rating = rating))
    
    def get_average_rating(self, trail_id: int) -> Decimal | None:
        average = self.rating_repo.get_average(trail_id)
        if average is None:
            return None
        return round(average, 1)