from typing import Optional

from Models.commentModel import Comment
from Models.result import Result, ResultType
from Repositories.commentRepo import CommentRepository
from Repositories.trailRepo import TrailRepository


class CommentService:
    def __init__(self, comment_repo: CommentRepository, trail_repo: TrailRepository):
        self.comment_repo = comment_repo
        self.trail_repo = trail_repo

    def add_comment(
        self,
        user_id: int,
        trail_id: int,
        title: str,
        body: str,
        image_id: Optional[str] = None,
    ) -> Result[Comment | None]:
        # Normalizacija: trim, prazan string -> None
        title = title.strip()
        body = body.strip()
        image_id = self._clean(image_id)

        if not title:
            return Result[None](ResultType.failed, "Title is required", None)
        if len(title) > 100:
            return Result[None](ResultType.failed, "Title must be at most 100 characters", None)

        if not body:
            return Result[None](ResultType.failed, "Text is required", None)

        if image_id is not None and len(image_id) > 255:
            return Result[None](ResultType.failed, "Image id must be at most 255 characters", None)

        trail = self.trail_repo.get_trail(trail_id)
        if trail is None:
            return Result[None](ResultType.failed, "Trail not found", None)

        comment = Comment(user_id=user_id, trail_id=trail_id, title=title, body=body, image_id=image_id)
        return self.comment_repo.insert_trail(comment)

    def list_comments(self, trail_id: int) -> list[Comment]:
        return self.comment_repo.list_comments(trail_id)

    # funkcija da proveri da li je string samo prazna mesta, cleanup
    @staticmethod
    def _clean(value: Optional[str]) -> Optional[str]:
        if value is None:
            return None
        value = value.strip()
        return value or None