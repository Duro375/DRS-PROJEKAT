import re
from datetime import date
from typing import Optional

import bcrypt

from Models.result import Result, ResultType
from Models.userModel import User, UserRole
from Repositories.authRepo import AuthRepository

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
MIN_PASSWORD_LENGTH = 8
MAX_PASSWORD_BYTES = 72  # bcrypt ignorise sve preko 72 bajta


class AuthService:
    def __init__(self, auth_repo: AuthRepository):
        self.auth_repo = auth_repo

    def register(
        self,
        first_name: str,
        last_name: str,
        email: str,
        password: str,
        birth_date: Optional[date] = None,
        gender: Optional[str] = None,
        country: Optional[str] = None,
        street: Optional[str] = None,
        street_number: Optional[str] = None,
        image_id: Optional[str] = None,
    ) -> Result[User | None]:
        
        # Normalizacija: trim, email malim slovima, prazan string -> None
        first_name = first_name.strip()
        last_name = last_name.strip()
        email = email.strip().lower()
        gender = self._clean(gender)
        country = self._clean(country)
        street = self._clean(street)
        street_number = self._clean(street_number)
        image_id = self._clean(image_id)

        error = self._validate_registration(
            first_name, last_name, email, password,
            birth_date, gender, country, street, street_number, image_id,
        )
        if error:
            return Result[None](ResultType.failed, error, None)

        user = User(
            first_name=first_name,
            last_name=last_name,
            email=email,
            password_hash=self._hash_password(password),
            birth_date=birth_date,
            gender=gender,
            country=country,
            street=street,
            street_number=street_number,
            image_id=image_id,
            role=UserRole.reader,
        )

        return self.auth_repo.register(user)

    def login(self, email: str, password: str) -> Result[User | None]:
        email = email.strip().lower()
        if not email or not password or len(password.encode("utf-8")) > MAX_PASSWORD_BYTES:
            return Result[None](ResultType.failed, "Invalid email or password", None)

        user = self.auth_repo.find_by_email(email)
        if user is None or not bcrypt.checkpw(
            password.encode("utf-8"), user.password_hash.encode("utf-8")
        ):
            return Result[None](ResultType.failed, "Invalid email or password", None)

        return Result[User](ResultType.success, "Login successful", user)

    def get_user_by_id(self, user_id: int) -> User | None:
        return self.auth_repo.find_by_id(user_id)

    # funkcija da proveri da li je string samo prazna mesta, cleanup
    @staticmethod
    def _clean(value: Optional[str]) -> Optional[str]:
        if value is None:
            return None
        value = value.strip()
        return value or None

    # hash lozinke
    @staticmethod
    def _hash_password(password: str) -> str:
        return bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")

    # validator podataka
    @staticmethod
    def _validate_registration(
        first_name: str,
        last_name: str,
        email: str,
        password: str,
        birth_date: Optional[date],
        gender: Optional[str],
        country: Optional[str],
        street: Optional[str],
        street_number: Optional[str],
        image_id: Optional[str],
    ) -> Optional[str]:
        if not first_name:
            return "First name is required"
        if len(first_name) > 50:
            return "First name must be at most 50 characters"

        if not last_name:
            return "Last name is required"
        if len(last_name) > 50:
            return "Last name must be at most 50 characters"

        if not email:
            return "Email is required"
        if len(email) > 255 or not EMAIL_RE.match(email):
            return "Email is not valid"

        if len(password) < MIN_PASSWORD_LENGTH:
            return f"Password must be at least {MIN_PASSWORD_LENGTH} characters"
        if len(password.encode("utf-8")) > MAX_PASSWORD_BYTES:
            return "Password is too long"

        if birth_date is not None and birth_date > date.today():
            return "Birth date cannot be in the future"

        if gender is not None and len(gender) != 1:
            return "Gender must be a single character"

        if country is not None and len(country) > 100:
            return "Country must be at most 100 characters"
        if street is not None and len(street) > 150:
            return "Street must be at most 150 characters"
        if street_number is not None and len(street_number) > 20:
            return "Street number must be at most 20 characters"
        if image_id is not None and len(image_id) > 255:
            return "Image id must be at most 255 characters"

        return None