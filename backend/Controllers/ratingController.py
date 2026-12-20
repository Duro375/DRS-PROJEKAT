from typing import Callable

from flask import Blueprint, jsonify, request
from flask_jwt_extended import get_jwt
from redis import Redis

from Help.roles import role_required
from Models.result import ResultType
from Models.userModel import UserRole
from Services.ratingService import RatingService


def create_rating_blueprint(
    red: Redis,
    get_rating_service: Callable[[], RatingService],
) -> Blueprint:
    bp = Blueprint("rating", __name__, url_prefix="/api/trails")

    logged_in = role_required(red, UserRole.admin, UserRole.author, UserRole.reader)

    @bp.post("/<int:trail_id>/rating")
    @logged_in
    def rate_trail(trail_id: int):
        body = request.get_json(silent=True)
        if not isinstance(body, dict):
            return jsonify(message="Request body must be valid JSON"), 400

        rating = body.get("rating")
        if not isinstance(rating, int):
            return jsonify(message="rating must be a whole number"), 400

        res = get_rating_service().rate_trail(int(get_jwt()["sub"]), trail_id, rating)
        if res.rt != ResultType.success:
            return jsonify(message=res.message), 400

        return jsonify(message=res.message), 201

    @bp.get("/<int:trail_id>/rating")
    @logged_in
    def get_average_rating(trail_id: int):
        average = get_rating_service().get_average_rating(trail_id)
        return jsonify(average=float(average) if average is not None else None), 200

    return bp