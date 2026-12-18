from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from Models.userModel import User, UserRole
from Models.result import ResultType, Result

class AuthRepository:
    def __init__(self, db: Session):
        self.db = db

    def register(self, user: User) -> User:
        self.db.add(user)

        try:
            self.db.commit()
        except IntegrityError:
            self.db.rollback()
            return Result[None](ResultType.failed, "Email already exist")

        self.db.refresh(user)  
        return Result[User](ResultType.success, "Created new user", user)

