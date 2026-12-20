from typing import Callable

from flask import Blueprint, jsonify
from flask_jwt_extended import get_jwt
from redis import Redis

from Help.roles import role_required
from Models.result import ResultType
from Models.userModel import UserRole
from Services.favoriteTrailService import FavoriteTrailService


def create_favorite_trail_blueprint(
    red: Redis,
    get_favorite_service: Callable[[], FavoriteTrailService],
) -> Blueprint:
    bp = Blueprint("favorite_trail", __name__, url_prefix="/api/trails")

    logged_in = role_required(red, UserRole.admin, UserRole.author, UserRole.reader)

    @bp.post("/<int:trail_id>/favorite")
    @logged_in
    def add_favorite(trail_id: int):
        res = get_favorite_service().add_favorite(int(get_jwt()["sub"]), trail_id)
        if res.rt != ResultType.success:
            return jsonify(message=res.message), 400

        return jsonify(message=res.message), 201

    @bp.delete("/<int:trail_id>/favorite")
    @logged_in
    def remove_favorite(trail_id: int):
        if not get_favorite_service().remove_favorite(int(get_jwt()["sub"]), trail_id):
            return jsonify(message="Trail is not in favorites"), 404

        return jsonify(message="Removed from favorites"), 200

    @bp.get("/favorites")
    @logged_in
    def list_favorites():
        favorites = get_favorite_service().list_favorites(int(get_jwt()["sub"]))
        return jsonify(favorites=[{"trail_id": f.trail_id} for f in favorites]), 200

    return bp