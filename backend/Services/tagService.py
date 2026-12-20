from Models.tagModel import Tag
from Repositories.tagRepo import TagRepository


class TagService:
    def __init__(self, tag_repo: TagRepository):
        self.tag_repo = tag_repo

    def list_tags(self) -> list[Tag]:
        return self.tag_repo.list_tags()