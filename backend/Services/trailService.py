from typing import Optional

from Models.result import Result, ResultType
from Models.tagModel import Tag
from Models.trailInput import TrailInput
from Models.trailModel import Trail
from Repositories.tagRepo import TagRepository
from Repositories.trailRepo import TrailRepository

class TrailService:
    def __init__(self, trail_repo: TrailRepository, tag_repo: TagRepository):
        self.trailRepo = trail_repo
        self.tag_repo = tag_repo

    def register_trail(self, user_id: int, data: TrailInput) -> Result[Trail | None]:
        self._normalize(data)

        tags = self.tag_repo.get_tags(data.tag_ids)

        error = self._validate_trail(data, tags)
        if error:
            return Result[None](ResultType.failed, error, None)

        trail = Trail(
            user_id=user_id,
            name=data.name,
            mountain_range=data.mountain_range,
            trail_type=data.trail_type,
            length_km=data.length_km,
            total_ascent_m=data.total_ascent_m,
            highest_point_m=data.highest_point_m,
            highest_point_latitude=data.highest_point_latitude,
            highest_point_longitude=data.highest_point_longitude,
            recommended_season=data.recommended_season,
            start_time_of_day=data.start_time_of_day,
            estimated_duration_min=data.estimated_duration_min,
            difficulty=data.difficulty,
            recommended_group_size=data.recommended_group_size,
            required_equipment=data.required_equipment,
            route_description=data.route_description,
            image_id=data.image_id,
            tags=tags,
        )

        return self.trailRepo.insert_trail(trail)

    def list_of_trails(self) -> list[Trail]:
        return self.trailRepo.list_trails()

    def get_trail(self, trail_id: int) -> Trail | None:
        return self.trailRepo.get_trail(trail_id)

    def delete_trail(self, user_id: int, trail_id: int) -> Result[None]:
        trail = self.trailRepo.get_trail(trail_id)
        if trail is None:
            return Result[None](ResultType.failed, "Trail not found", None)
        if trail.user_id != user_id:
            return Result[None](ResultType.failed,"This user can't delete this trail", None)

        self.trailRepo.delete_trail(trail_id)
        return Result[None](ResultType.success, "Trail deleted", None)

    def update_trail(self, user_id: int, trail_id: int, data: TrailInput) -> Result[None]:
        trail = self.trailRepo.get_trail(trail_id)
        if trail is None:
            return Result[None](ResultType.failed, "Trail not found", None)
        if trail.user_id != user_id:
            return Result[None](ResultType.failed,"This user can't update this trail", None)

        self._normalize(data)

        tags = self.tag_repo.get_tags(data.tag_ids)

        error = self._validate_trail(data, tags)
        if error:
            return Result[None](ResultType.failed, error, None)

        update = self.trailRepo.update_trail(
            trail_id=trail_id,
            name=data.name,
            mountain_range=data.mountain_range,
            trail_type=data.trail_type,
            length_km=data.length_km,
            total_ascent_m=data.total_ascent_m,
            highest_point_m=data.highest_point_m,
            difficulty=data.difficulty,
            highest_point_latitude=data.highest_point_latitude,
            highest_point_longitude=data.highest_point_longitude,
            recommended_season=data.recommended_season,
            start_time_of_day=data.start_time_of_day,
            estimated_duration_min=data.estimated_duration_min,
            recommended_group_size=data.recommended_group_size,
            required_equipment=data.required_equipment,
            route_description=data.route_description,
            image_id=data.image_id,
            tags=tags,
        )
        if not update:
            return Result[None](ResultType.failed, "Invalid trail data", None)

        return Result[None](ResultType.success, "Trail updated", None)

    # Normalizacija: trim, prazan string -> None (menja data na licu mesta)
    @classmethod
    def _normalize(cls, data: TrailInput) -> None:
        data.name = data.name.strip()
        data.mountain_range = data.mountain_range.strip()
        data.required_equipment = cls._clean(data.required_equipment)
        data.route_description = cls._clean(data.route_description)
        data.image_id = cls._clean(data.image_id)
        data.tag_ids = data.tag_ids or []

    # funkcija da proveri da li je string samo prazna mesta, cleanup
    @staticmethod
    def _clean(value: Optional[str]) -> Optional[str]:
        if value is None:
            return None
        value = value.strip()
        return value or None

    # validator podataka
    @staticmethod
    def _validate_trail(data: TrailInput, tags: list[Tag]) -> Optional[str]:
        if not data.name:
            return "Name is required"
        if len(data.name) > 200:
            return "Name must be at most 200 characters"

        if not data.mountain_range:
            return "Mountain range is required"
        if len(data.mountain_range) > 100:
            return "Mountain range must be at most 100 characters"

        if data.trail_type is None:
            return "Trail type is required"

        if data.length_km is None:
            return "Length is required"
        if data.length_km <= 0 or data.length_km >= 10000:
            return "Length must be between 0 and 10000 km"

        if data.total_ascent_m is None:
            return "Total ascent is required"
        if data.total_ascent_m < 0:
            return "Total ascent can't be negative"

        if data.highest_point_m is None:
            return "Highest point is required"

        if data.highest_point_latitude is None:
            return "Highest point latitude can't be empty"
        if data.highest_point_latitude < -90 or data.highest_point_latitude > 90:
            return "Highest point latitude is out of range"

        if data.highest_point_longitude is None:
            return "Highest point longitude can't be empty"
        if data.highest_point_longitude < -180 or data.highest_point_longitude > 180:
            return "Highest point longitude is out of range"

        if data.estimated_duration_min is not None and data.estimated_duration_min <= 0:
            return "Estimated duration must be greater than 0"

        if data.difficulty is None:
            return "Difficulty is required"

        if data.recommended_group_size is not None and data.recommended_group_size <= 0:
            return "Group size must be greater than 0"

        if data.image_id is not None and len(data.image_id) > 255:
            return "Image id must be at most 255 characters"

        if len(tags) != len(set(data.tag_ids)):
            return "Unknown tag"

        return None
