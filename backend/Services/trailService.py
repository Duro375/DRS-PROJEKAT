from decimal import Decimal
from typing import Optional

from Models.result import Result, ResultType
from Models.tagModel import Tag
from Models.trailModel import Difficulty, Season, TimeOfDay, Trail, TrailRole
from Repositories.tagRepo import TagRepository
from Repositories.trailRepo import TrailRepository

class TrailService:
    def __init__(self, trail_repo: TrailRepository, tag_repo: TagRepository):
        self.trailRepo = trail_repo
        self.tag_repo = tag_repo
    
    def register_trail(
        self,
        user_id: int,
        name: str,
        mountain_range: str,
        trail_type: TrailRole,
        length_km: Decimal,
        total_ascent_m: int,
        highest_point_m: int,
        difficulty: Difficulty,
        highest_point_latitude: Optional[Decimal] = None,
        highest_point_longitude: Optional[Decimal] = None,
        recommended_season: Optional[Season] = None,
        start_time_of_day: Optional[TimeOfDay] = None,
        estimated_duration_min: Optional[int] = None,
        recommended_group_size: Optional[int] = None,
        required_equipment: Optional[str] = None,
        route_description: Optional[str] = None,
        image_id: Optional[str] = None,
        tag_ids: Optional[list[int]] = None,
    ) -> Result[Trail | None]:

        # Normalizacija: trim, prazan string -> None
        name = name.strip()
        mountain_range = mountain_range.strip()
        required_equipment = self._clean(required_equipment)
        route_description = self._clean(route_description)
        image_id = self._clean(image_id)
        tag_ids = tag_ids or []

        tags = self.tag_repo.get_tags(tag_ids)

        error = self._validate_trail(
            name, mountain_range, trail_type, length_km,
            total_ascent_m, highest_point_m, difficulty,
            highest_point_latitude, highest_point_longitude,
            recommended_season, start_time_of_day,
            estimated_duration_min, recommended_group_size, image_id,
            tags, tag_ids,
        )
        if error:
            return Result[None](ResultType.failed, error, None)

        trail = Trail(
            user_id=user_id,
            name=name,
            mountain_range=mountain_range,
            trail_type=trail_type,
            length_km=length_km,
            total_ascent_m=total_ascent_m,
            highest_point_m=highest_point_m,
            highest_point_latitude=highest_point_latitude,
            highest_point_longitude=highest_point_longitude,
            recommended_season=recommended_season,
            start_time_of_day=start_time_of_day,
            estimated_duration_min=estimated_duration_min,
            difficulty=difficulty,
            recommended_group_size=recommended_group_size,
            required_equipment=required_equipment,
            route_description=route_description,
            image_id=image_id,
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

    def update_trail(
        self, 
        user_id: int,
        trail_id: int,
        name: str,
        mountain_range: str,
        trail_type: TrailRole,
        length_km: Decimal,
        total_ascent_m: int,
        highest_point_m: int,
        difficulty: Difficulty,
        highest_point_latitude: Optional[Decimal] = None,
        highest_point_longitude: Optional[Decimal] = None,
        recommended_season: Optional[Season] = None,
        start_time_of_day: Optional[TimeOfDay] = None,
        estimated_duration_min: Optional[int] = None,
        recommended_group_size: Optional[int] = None,
        required_equipment: Optional[str] = None,
        route_description: Optional[str] = None,
        image_id: Optional[str] = None,
        tag_ids: Optional[list[int]] = None,) -> Result[Trail | None]:

        trail = self.trailRepo.get_trail(trail_id)
        if trail is None:
            return Result[None](ResultType.failed, "Trail not found", None)
        if trail.user_id != user_id:
            return Result[None](ResultType.failed,"This user can't update this trail", None)
        
        # Normalizacija: trim, prazan string -> None
        name = name.strip()
        mountain_range = mountain_range.strip()
        required_equipment = self._clean(required_equipment)
        route_description = self._clean(route_description)
        image_id = self._clean(image_id)
        tag_ids = tag_ids or []

        tags = self.tag_repo.get_tags(tag_ids)

        error = self._validate_trail(
            name, mountain_range, trail_type, length_km,
            total_ascent_m, highest_point_m, difficulty,
            highest_point_latitude, highest_point_longitude,
            recommended_season, start_time_of_day,
            estimated_duration_min, recommended_group_size, image_id,
            tags, tag_ids,
        )
        if error:
            return Result[None](ResultType.failed, error, None)
        
        update = self.trailRepo.update_trail(
            trail_id=trail_id,
            name=name,
            mountain_range=mountain_range,
            trail_type=trail_type,
            length_km=length_km,
            total_ascent_m=total_ascent_m,
            highest_point_m=highest_point_m,
            difficulty=difficulty,
            highest_point_latitude=highest_point_latitude,
            highest_point_longitude=highest_point_longitude,
            recommended_season=recommended_season,
            start_time_of_day=start_time_of_day,
            estimated_duration_min=estimated_duration_min,
            recommended_group_size=recommended_group_size,
            required_equipment=required_equipment,
            route_description=route_description,
            image_id=image_id,
            tags=tags,
        )
        if not update:
            return Result[None](ResultType.failed, "Invalid trail data", None)

        return Result[None](ResultType.success, "Trail updated", None)
        

    # funkcija da proveri da li je string samo prazna mesta, cleanup
    @staticmethod
    def _clean(value: Optional[str]) -> Optional[str]:
        if value is None:
            return None
        value = value.strip()
        return value or None

    # validator podataka
    @staticmethod
    def _validate_trail(
        name: str,
        mountain_range: str,
        trail_type: TrailRole,
        length_km: Decimal,
        total_ascent_m: int,
        highest_point_m: int,
        difficulty: Difficulty,
        highest_point_latitude: Optional[Decimal] = None,
        highest_point_longitude: Optional[Decimal] = None,
        recommended_season: Optional[Season] = None,
        start_time_of_day: Optional[TimeOfDay] = None,
        estimated_duration_min: Optional[int] = None,
        recommended_group_size: Optional[int] = None,
        image_id: Optional[str] = None,
        tags: list[Tag] = None,
        tag_ids: list[int] = None,
    ) -> Optional[str]:
        if not name:
            return "Name is required"
        if len(name) > 200:
            return "Name must be at most 200 characters"

        if not mountain_range:
            return "Mountain range is required"
        if len(mountain_range) > 100:
            return "Mountain range must be at most 100 characters"

        if trail_type is None:
            return "Trail type is required"

        if length_km is None:
            return "Length is required"
        if length_km <= 0 or length_km >= 10000:
            return "Length must be between 0 and 10000 km"

        if total_ascent_m is None:
            return "Total ascent is required"
        if total_ascent_m < 0:
            return "Total ascent can't be negative"

        if highest_point_m is None:
            return "Highest point is required"

        if highest_point_latitude is None:
            return "Highest point latitude can't be empty"
        if highest_point_latitude < -90 or highest_point_latitude > 90:
            return "Highest point latitude is out of range"

        if highest_point_longitude is None:
            return "Highest point longitude can't be empty"
        if highest_point_longitude < -180 or highest_point_longitude > 180:
            return "Highest point longitude is out of range"

        if estimated_duration_min is not None and estimated_duration_min <= 0:
            return "Estimated duration must be greater than 0"

        if difficulty is None:
            return "Difficulty is required"

        if recommended_group_size is not None and recommended_group_size <= 0:
            return "Group size must be greater than 0"

        if image_id is not None and len(image_id) > 255:
            return "Image id must be at most 255 characters"
        
        if len(tags) != len(set(tag_ids)):
            return "Unknown tag"

        return None