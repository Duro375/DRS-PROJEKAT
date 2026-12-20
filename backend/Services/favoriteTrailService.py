from Models.favoriteTrailModel import FavoriteTrail
from Models.result import Result, ResultType
from Repositories.favoriteTrailRepo import FavoriteTrailRepository
from Repositories.trailRepo import TrailRepository


class FavoriteTrailService:
    def __init__(self, favorite_repo: FavoriteTrailRepository, trail_repo: TrailRepository):
        self.favorite_repo = favorite_repo
        self.trail_repo = trail_repo

    def add_favorite(self, user_id: int, trail_id: int) -> Result[FavoriteTrail | None]:
        trail = self.trail_repo.get_trail(trail_id)
        if trail is None:
            return Result[None](ResultType.failed, "Trail not found", None)
        if trail.user_id == user_id:
            return Result[None](ResultType.failed, "You can't add your own trail to favorites", None)

        return self.favorite_repo.insert_trail(user_id, trail_id)

    def list_favorites(self, user_id: int) -> list[FavoriteTrail]:
        return self.favorite_repo.get_favorite_trails(user_id)

    def remove_favorite(self, user_id: int, trail_id: int) -> bool:
        return self.favorite_repo.delete_trail(user_id, trail_id)