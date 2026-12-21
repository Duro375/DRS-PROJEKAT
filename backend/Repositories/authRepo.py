from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from Models.userModel import User, UserRole
from Models.result import ResultType, Result

class AuthRepository:
    def __init__(self, db: Session):
        self.db = db

    def register(self, user: User) -> Result[User | None]:
        self.db.add(user)

        try:
            self.db.commit()
        except IntegrityError:
            self.db.rollback()
            return Result[None](ResultType.failed, "Email already exists", None)

        self.db.refresh(user)
        return Result[User](ResultType.success, "Created new user", user)

    def find_by_email(self, email: str) -> User | None:
        return self.db.scalar(select(User).where(User.email == email))

    def find_by_id(self, user_id: int) -> User | None:
        return self.db.get(User, user_id)

