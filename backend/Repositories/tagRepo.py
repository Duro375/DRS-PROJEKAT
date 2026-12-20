from sqlalchemy import select
from sqlalchemy.orm import Session

from Models.tagModel import Tag

class TagRepository:
    def __init__(self, db: Session):
        self.db = db

    def list_tags(self) -> list[Tag]:
        return list(self.db.scalars(select(Tag).order_by(Tag.id)).all())

    def get_tags(self, tag_ids: list[int]) -> list[Tag]:
        return list(self.db.scalars(select(Tag).where(Tag.id.in_(tag_ids))).all())