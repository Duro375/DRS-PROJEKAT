from decimal import Decimal

from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from Models.commentModel import Comment
from Models.result import Result, ResultType

class CommentRepository:
    def __init__(self, db: Session):
        self.db = db
    
    def insert_trail(self, comment: Comment) -> Result[Comment | None]:
        self.db.add(comment)

        try:
            self.db.commit()
        except IntegrityError:
            self.db.rollback()
            return Result[None](ResultType.failed, "Invalid comment data", None)

        self.db.refresh(comment)
        return Result[Comment](ResultType.success, "Created new comment", comment)

    def list_comments(self, trail_id: int) -> list[Comment]:
        return list(self.db.scalars(select(Comment).where(Comment.trail_id == trail_id)).all())