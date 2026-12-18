from datetime import date
from typing import Callable

from flask import Blueprint, jsonify, request
from flask_jwt_extended import create_access_token, decode_token

import redis

from Models.result import ResultType
from Models.userModel import User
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
        return (
            jsonify(
                token=token,
                user={
                    "first_name": user.first_name,
                    "email": user.email,
                    "role": user.role.value,
                },
            ),
            201,
        )

    return bp