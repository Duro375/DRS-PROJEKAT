from typing import Callable

from flask import Blueprint, jsonify
from flask_jwt_extended import get_jwt
from redis import Redis

from Help.roles import role_required
from Models.userModel import UserRole
from Repositories.adminRepo import AdminRepository


def create_admin_blueprint(
    red: Redis,
    get_admin_repository: Callable[[], AdminRepository],
) -> Blueprint:
    bp = Blueprint("admin", __name__, url_prefix="/api/admin")

    admin_only = role_required(red, UserRole.admin)

    @bp.get("/users")
    @admin_only
    def list_users():
        users = get_admin_repository().list_users()
        return jsonify(
            users=[
                {
                    "id": user.id,
                    "first_name": user.first_name,
                    "last_name": user.last_name,
                    "email": user.email,
                    "role": user.role.value,
                }
                for user in users
            ]
        )

    @bp.delete("/users/<int:user_id>")
    @admin_only
    def delete_user(user_id: int):
        if str(user_id) == get_jwt()["sub"]:
            return jsonify(message="You cannot delete your own account."), 409

        email = get_admin_repository().delete_user(user_id)
        if email is None:
            return jsonify(message="User not found."), 404

        for key in red.scan_iter(match="session:*"):
            if red.hget(key, "email") == email:
                red.delete(key)

        return "", 204

    return bp