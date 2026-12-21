import cloudinary
import cloudinary.uploader

from decimal import Decimal, InvalidOperation
from typing import Callable

from flask import Blueprint, jsonify, request
from flask_jwt_extended import get_jwt
from redis import Redis

from Help.roles import role_required
from Models.result import ResultType
from Models.trailInput import TrailInput
from Models.trailModel import Difficulty, Season, TimeOfDay, TrailRole
from Models.userModel import UserRole
from Services.tagService import TagService
from Services.trailService import TrailService


def _parse_trail(body):
    try:
        trail_type = TrailRole(body.get("trail_type"))
    except ValueError:
        return None, "trail_type is not valid"

    try:
        length_km = Decimal(str(body.get("length_km")))
    except InvalidOperation:
        return None, "length_km is not valid"
    
    try:
        highest_point_latitude = Decimal(str(body.get("highest_point_latitude")))
    except InvalidOperation:
        return None, "highest_point_latitude is not valid"
    
    try:
        highest_point_longitude = Decimal(str(body.get("highest_point_longitude")))
    except InvalidOperation:
        return None, "highest_point_longitude is not valid"
    
    recommended_season = None
    if body.get("recommended_season") is not None:
        try:
            recommended_season = Season(body.get("recommended_season"))
        except ValueError:
            return None, "recommended_season is not valid"

    start_time_of_day = None
    if body.get("start_time_of_day") is not None:
        try:
            start_time_of_day = TimeOfDay(body.get("start_time_of_day"))
        except ValueError:
            return None, "start_time_of_day is not valid"

    try:
        difficulty = Difficulty(body.get("difficulty"))
    except ValueError:
        return None, "difficulty is not valid"

    return TrailInput(
        name=body.get("name") or "",
        mountain_range=body.get("mountain_range") or "",
        trail_type=trail_type,
        length_km=length_km,
        total_ascent_m=body.get("total_ascent_m"),
        highest_point_m=body.get("highest_point_m"),
        difficulty=difficulty,
        highest_point_latitude=highest_point_latitude,
        highest_point_longitude=highest_point_longitude,
        recommended_season=recommended_season,
        start_time_of_day=start_time_of_day,
        estimated_duration_min=body.get("estimated_duration_min"),
        recommended_group_size=body.get("recommended_group_size"),
        required_equipment=body.get("required_equipment"),
        route_description=body.get("route_description"),
        image_id=body.get("image_id"),
        tag_ids=body.get("tag_ids"),
    ), None

# pretvara stazu u recnik za jsonify (enum -> tekst, Decimal -> broj)
def _trail_to_dict(trail):
    return {
        "id": trail.id,
        "user_id": trail.user_id,
        "name": trail.name,
        "mountain_range": trail.mountain_range,
        "trail_type": trail.trail_type.value,
        "length_km": float(trail.length_km),
        "total_ascent_m": trail.total_ascent_m,
        "highest_point_m": trail.highest_point_m,
        "highest_point_latitude": float(trail.highest_point_latitude) if trail.highest_point_latitude is not None else None,
        "highest_point_longitude": float(trail.highest_point_longitude) if trail.highest_point_longitude is not None else None,
        "recommended_season": trail.recommended_season.value if trail.recommended_season else None,
        "start_time_of_day": trail.start_time_of_day.value if trail.start_time_of_day else None,
        "estimated_duration_min": trail.estimated_duration_min,
        "difficulty": trail.difficulty.value,
        "recommended_group_size": trail.recommended_group_size,
        "required_equipment": trail.required_equipment,
        "route_description": trail.route_description,
        "image_id": trail.image_id,
        "tags": [{"id": tag.id, "name": tag.name} for tag in trail.tags],
        "image_url": cloudinary.CloudinaryImage(trail.image_id).build_url(secure=True) if trail.image_id else None,
    }

def create_trail_blueprint(
    red: Redis,
    get_trail_service: Callable[[], TrailService],
    get_tag_service: Callable[[], TagService],
) -> Blueprint:
    bp = Blueprint("trail", __name__, url_prefix="/api/trails")

    author_only = role_required(red, UserRole.author)
    logged_in = role_required(red, UserRole.admin, UserRole.author, UserRole.reader)

    @bp.post("")
    @author_only
    def add_trail():
        body = request.get_json(silent=True)
        if not isinstance(body, dict):
            return jsonify(message="Request body must be valid JSON"), 400
        
        data, error = _parse_trail(body)
        if error:
            return jsonify(message=error), 400

        res = get_trail_service().register_trail(int(get_jwt()["sub"]), data)

        if res.rt != ResultType.success:
            return jsonify(message=res.message), 400

        return jsonify(id=res.data.id), 201
    
    @bp.put("/<int:trail_id>")
    @author_only
    def update_trail(trail_id: int):
        body = request.get_json(silent=True)
        if not isinstance(body, dict):
            return jsonify(message="Request body must be valid JSON"), 400
        
        data, error = _parse_trail(body)
        if error:
            return jsonify(message=error), 400
        
        res = get_trail_service().update_trail(int(get_jwt()["sub"]), trail_id, data)

        if res.rt != ResultType.success:
            return jsonify(message=res.message), 400

        return jsonify(id=trail_id), 200
    
    @bp.delete("/<int:trail_id>")
    @author_only
    def delete_trail(trail_id: int):
        res = get_trail_service().delete_trail(int(get_jwt()["sub"]), trail_id)

        if res.rt != ResultType.success:
            return jsonify(message=res.message), 400

        return jsonify(id=trail_id), 200

    @bp.get("")
    @logged_in
    def get_all_trails():
        trails = get_trail_service().list_of_trails()
        return jsonify(trails=[_trail_to_dict(t) for t in trails]), 200

    @bp.get("/<int:trail_id>")
    @logged_in
    def get_trail(trail_id: int):
        trail = get_trail_service().get_trail(trail_id)
        if trail is None:
            return jsonify(message="Trail not found"), 404

        return jsonify(_trail_to_dict(trail)), 200

    @bp.get("/tags")
    @logged_in
    def list_tags():
        tags = get_tag_service().list_tags()
        return jsonify(tags=[{"id": tag.id, "name": tag.name} for tag in tags]), 200
    
    @bp.post("/upload")
    @author_only
    def upload():
        file = request.files.get("image")

        if not file:
            return {"message": "Image was not provided"}, 400

        result = cloudinary.uploader.upload(file)

        idImage = result["public_id"] 
        urlImage = result["secure_url"]

        return {"image_id": idImage}, 201

    return bp