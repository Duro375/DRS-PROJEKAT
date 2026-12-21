from datetime import date
from typing import Callable

from flask import Blueprint, jsonify, request
from flask_jwt_extended import create_access_token, decode_token, get_jwt_identity

import redis

from Help.roles import role_required
from Models.result import ResultType
from Models.userModel import User, UserRole
from Services.authService import AuthService  # prilagodi putanju

# pomoc pri parsiranju zaglavlja
REGISTER_STRING_FIELDS = (
    "first_name",
    "last_name",
    "email",
    "password",
    "birth_date",
    "gender",
    "country",
    "street",
    "street_number",
)

#vreme isteka u sekundama
TOKEN_TTL = 600

def create_auth_blueprint(get_auth_service: Callable[[], AuthService], red: redis) -> Blueprint:
    bp = Blueprint("auth", __name__, url_prefix="/api")

    def create_session(user: User) -> dict:
        token = create_access_token(
            identity=str(user.id),
            additional_claims={"role": user.role.value},
        )
        # ne bi bilo dobro da cuvamo ceo token u redis pa uzimamo id koji dobijemo iz tokena, pa to stavljamo kao kljuc
        jti = decode_token(token)["jti"]
        
        # uzeo sam ovako da bi bilo jasnije kada gledamo u redis bazu da znamo sta je sta
        key = f"session:{jti}"
        red.hset(key, mapping={
            "first_name": user.first_name,
            "email": user.email,
            "role": user.role.value,
        })
        red.expire(key, TOKEN_TTL)

        # fromiranje povratnog requesta
        return {
            "token": token,
            "user": {
                "first_name": user.first_name,
                "email": user.email,
                "role": user.role.value,
            },
        }

    authenticated_user = role_required(
        red, UserRole.reader, UserRole.author, UserRole.admin
    )

    @bp.get("/users/me")
    @authenticated_user
    def get_current_user():
        user = get_auth_service().get_user_by_id(int(get_jwt_identity()))
        if user is None:
            return jsonify(message="User not found"), 404

        return jsonify(
            user={
                "id": user.id,
                "first_name": user.first_name,
                "last_name": user.last_name,
                "email": user.email,
                "birth_date": user.birth_date.isoformat() if user.birth_date else None,
                "gender": user.gender,
                "country": user.country,
                "street": user.street,
                "street_number": user.street_number,
                "image_id": user.image_id,
                "role": user.role.value,
            }
        )

    @bp.post("/register")
    def register():
        body = request.get_json(silent=True)
        if not isinstance(body, dict):
            return jsonify(message="Request body must be valid JSON"), 400

        # provera da li su svi podaci poslati
        for field in REGISTER_STRING_FIELDS:
            value = body.get(field)
            if value is not None and not isinstance(value, str):
                return jsonify(message=f"{field} must be a string"), 400

        # Datum rodjenja: YYYY-MM-DD, izmeniti ako se ne poklapa sa react
        birth_date = None
        raw_birth_date = body.get("birth_date")
        if raw_birth_date:
            try:
                birth_date = date.fromisoformat(raw_birth_date)
            except ValueError:
                return jsonify(message="birth_date must be in YYYY-MM-DD format"), 400

        # poziv servise da izvrsi registraciju
        res = get_auth_service().register(
            first_name=body.get("first_name") or "",
            last_name=body.get("last_name") or "",
            email=body.get("email") or "",
            password=body.get("password") or "",
            birth_date=birth_date,
            gender=body.get("gender"),
            country=body.get("country"),
            street=body.get("street"),
            street_number=body.get("street_number"),
        )

        if res.rt != ResultType.success:
            return jsonify(message=res.message), 400

        user = res.data
        assert isinstance(user, User)

        # vracanje povratnog requesta
        return jsonify(create_session(user)), 201

    @bp.post("/login")
    def login():
        body = request.get_json(silent=True)
        if not isinstance(body, dict):
            return jsonify(message="Request body must be valid JSON"), 400

        email = body.get("email")
        password = body.get("password")
        if not isinstance(email, str) or not isinstance(password, str):
            return jsonify(message="email and password must be strings"), 400

        res = get_auth_service().login(email=email, password=password)
        if res.rt != ResultType.success:
            return jsonify(message=res.message), 401

        user = res.data
        assert isinstance(user, User)
        return jsonify(create_session(user)), 200

    return bp