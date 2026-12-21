from typing import Callable

from flask import Blueprint, jsonify
from flask_jwt_extended import get_jwt
from redis import Redis

from Help.roles import role_required
from Models.userModel import UserRole
from Repositories.adminRepo import AdminRepository


REQUEST_TTL = 3600

def create_request_blueprint(
    red: Redis,
) -> Blueprint:
    bp = Blueprint("request", __name__, url_prefix="/api/request")

    admin_only = role_required(red, UserRole.admin)
    reader_only = role_required(red, UserRole.reader)

    @bp.post("")
    @reader_only
    def promote_request():
        jti = get_jwt()["jti"]
        user = red.hgetall(f"session:{jti}")

        email = user["email"]

        created = red.set(f"requests:{email}", "pending", nx=True, ex=REQUEST_TTL)

        if not created:
            return jsonify({"error": "Zahtev je već poslat"}), 409
        
        #deo koji koristi sockets da obavesti admina da je stigao request
        
        return jsonify({"message": "Zahtev poslat"}), 201
    
    return bp