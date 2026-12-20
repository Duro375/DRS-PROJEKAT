from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, selectinload

from Models.result import ResultType, Result
from decimal import Decimal
from typing import List, Optional

from Models.trailModel import Trail, TrailRole, Difficulty, Season, TimeOfDay
from Models.tagModel import Tag

class TrailRepository:
    def __init__(self, db: Session):
        self.db = db
    
    def insert_trail(self, trail: Trail) -> Result[Trail | None]:
        self.db.add(trail)

        try:
            self.db.commit()
        except IntegrityError:
            self.db.rollback()
            return Result[None](ResultType.failed, "Invalid trail data", None)

        self.db.refresh(trail)
        return Result[Trail](ResultType.success, "Created new trail", trail)
    
    def list_trails(self) -> List[Trail]:
        return list(self.db.scalars(select(Trail).options(selectinload(Trail.tags)).order_by(Trail.id)).all())

    def get_trail(self, trail_id: int) -> Trail | None:
        return self.db.get(Trail, trail_id)
    
    def delete_trail(self, trail_id: int) -> bool:
        trail = self.db.get(Trail, trail_id)
        if not trail:
            return False
        self.db.delete(trail)
        self.db.commit()
        return True

    def update_trail(
        self,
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
        tags: Optional[list[Tag]] = None,
    ) -> bool:
        trail = self.db.get(Trail, trail_id)
        if not trail:
            return False
        
        trail.name = name
        trail.mountain_range = mountain_range
        trail.trail_type = trail_type
        trail.length_km = length_km
        trail.total_ascent_m = total_ascent_m
        trail.highest_point_m = highest_point_m
        trail.difficulty = difficulty
        trail.highest_point_latitude = highest_point_latitude
        trail.highest_point_longitude = highest_point_longitude
        trail.recommended_season = recommended_season
        trail.start_time_of_day = start_time_of_day
        trail.estimated_duration_min = estimated_duration_min
        trail.recommended_group_size = recommended_group_size
        trail.required_equipment = required_equipment
        trail.route_description = route_description
        trail.image_id = image_id
        trail.tags = tags or []

        try:
            self.db.commit()
        except IntegrityError:
            self.db.rollback()
            return False

        self.db.refresh(trail)
        return True

