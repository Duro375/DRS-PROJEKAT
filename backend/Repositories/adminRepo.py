from sqlalchemy import select
from sqlalchemy.orm import Session

from Models.userModel import User, UserRole


class AdminRepository:
    def __init__(self, db: Session):
        self.db = db

    def list_users(self) -> list[User]:
        return list(self.db.scalars(select(User).order_by(User.id)).all())

    def get_user_by_email(self, email: str) -> User | None:
        return self.db.scalar(select(User).where(User.email == email))

    def promote_user_to_author(self, email: str) -> User | None:
        user = self.get_user_by_email(email)
        if user is None:
            return None
        if user.role == UserRole.author:
            return user
        if user.role != UserRole.reader:
            raise ValueError("Only reader accounts can be promoted to author")

        user.role = UserRole.author
        self.db.commit()
        self.db.refresh(user)
        return user

    def delete_user(self, user_id: int) -> str | None:
        user = self.db.get(User, user_id)
        if user is None:
            return None

        email = user.email
        self.db.delete(user)
        self.db.commit()
        return email
