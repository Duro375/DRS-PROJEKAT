from flask import Blueprint
from redis import Redis

from Models.userModel import UserRole
from Help.roles import role_required  


def create_admin_blueprint(red: Redis) -> Blueprint:
    bp = Blueprint("admin", __name__, url_prefix="/api/admin")

    admin_only = role_required(red, UserRole.admin)

    @bp.post("/")
    @admin_only
    def base():
        return "halooooooooooo admiiiiiiiiiiiiiiiin"

    return bp