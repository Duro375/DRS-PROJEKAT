from functools import wraps
from flask import jsonify
from flask_jwt_extended import get_jwt, verify_jwt_in_request
from redis import Redis
from Models.userModel import UserRole

def role_required(red: Redis, *allowed: UserRole):
    allowed_values = {r.value for r in allowed}
    def decorator(fn):
        @wraps(fn)
        def wrapper(*args, **kwargs):
            # verifikacija da ima tokena u request
            verify_jwt_in_request()

            # 2) jti -> sesija u Redisu -> role
            jti = get_jwt()["jti"]
            # bitno da je navedeno isto kao i hset iz authControllera
            role = red.hget(f"session:{jti}", "role")

            # 3) Role nije dozvoljen -> 403
            if role not in allowed_values:
                return jsonify(message="Forbidden"), 403

            return fn(*args, **kwargs)
        return wrapper
    return decorator