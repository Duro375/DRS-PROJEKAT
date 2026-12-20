from dataclasses import dataclass
from decimal import Decimal
from typing import Optional

from Models.trailModel import Difficulty, Season, TimeOfDay, TrailRole


# podaci staze koje salje frontend (nije tabela u bazi, ne nasledjuje Base)
@dataclass
class TrailInput:
    name: str
    mountain_range: str
    trail_type: TrailRole
    length_km: Decimal
    total_ascent_m: int
    highest_point_m: int
    difficulty: Difficulty
    highest_point_latitude: Optional[Decimal] = None
    highest_point_longitude: Optional[Decimal] = None
    recommended_season: Optional[Season] = None
    start_time_of_day: Optional[TimeOfDay] = None
    estimated_duration_min: Optional[int] = None
    recommended_group_size: Optional[int] = None
    required_equipment: Optional[str] = None
    route_description: Optional[str] = None
    image_id: Optional[str] = None
    tag_ids: Optional[list[int]] = None
