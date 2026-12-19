from sqlalchemy import select
from sqlalchemy.orm import Session

from Models.userModel import User


class AdminRepository:
    def __init__(self, db: Session):
        self.db = db

    def list_users(self) -> list[User]:
        return list(self.db.scalars(select(User).order_by(User.id)).all())

    def delete_user(self, user_id: int) -> str | None:
        user = self.db.get(User, user_id)
        if user is None:
            return None

        email = user.email
        self.db.delete(user)
        self.db.commit()
        return email
