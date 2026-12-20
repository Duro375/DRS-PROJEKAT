from typing import Callable

from flask import Blueprint, jsonify, request
from flask_jwt_extended import get_jwt
from redis import Redis

from Help.roles import role_required
from Models.result import ResultType
from Models.userModel import UserRole
from Services.commentService import CommentService


def create_comment_blueprint(
    red: Redis,
    get_comment_service: Callable[[], CommentService],
) -> Blueprint:
    bp = Blueprint("comment", __name__, url_prefix="/api/trails")

    logged_in = role_required(red, UserRole.admin, UserRole.author, UserRole.reader)

    @bp.post("/<int:trail_id>/comments")
    @logged_in
    def add_comment(trail_id: int):
        body = request.get_json(silent=True)
        if not isinstance(body, dict):
            return jsonify(message="Request body must be valid JSON"), 400

        title = body.get("title") or ""
        text = body.get("body") or ""
        image_id = body.get("image_id")
        if not isinstance(title, str) or not isinstance(text, str):
            return jsonify(message="title and body must be strings"), 400
        if image_id is not None and not isinstance(image_id, str):
            return jsonify(message="image_id must be a string"), 400

        res = get_comment_service().add_comment(
            user_id=int(get_jwt()["sub"]),
            trail_id=trail_id,
            title=title,
            body=text,
            image_id=image_id,
        )
        if res.rt != ResultType.success:
            return jsonify(message=res.message), 400

        return jsonify(id=res.data.id), 201

    @bp.get("/<int:trail_id>/comments")
    @logged_in
    def list_comments(trail_id: int):
        comments = get_comment_service().list_comments(trail_id)
        return jsonify(comments=[
            {
                "id": c.id,
                "user_id": c.user_id,
                "title": c.title,
                "body": c.body,
                "image_id": c.image_id,
            }
            for c in comments
        ]), 200

    return bp