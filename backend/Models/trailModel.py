import enum
from decimal import Decimal
from typing import Optional
from sqlalchemy.orm import Mapped, mapped_column, relationship
from Models.tagModel import Tag
from Models.trailTagModel import association_table

from sqlalchemy import Enum, ForeignKey, Identity, Integer, Numeric, SmallInteger, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from Models.userModel import Base, User

class TrailRole(str, enum.Enum):
    loop = "loop"
    one_way = "one_way"
    summit_climb = "summit_climb"
    ridge = "ridge"
    riverside = "riverside"

class Season(str, enum.Enum):
    spring = "spring"
    summer = "summer"
    autumn = "autumn"
    winter = "winter"
    year_round = "year_round"

class TimeOfDay(str,enum.Enum):
    morning = "morning"
    noon = "noon"
    afternoon = "afternoon"

class Difficulty(str, enum.Enum):
    easy = "easy"
    moderate = "moderate"
    hard = "hard"

class Trail(Base):
    __tablename__ = "trails"

    id: Mapped[int] = mapped_column(Integer, Identity(always=True), primary_key=True)
    user_id: Mapped[int] = mapped_column(Integer, ForeignKey(User.id),nullable=True)
    name: Mapped[str] = mapped_column(String(200), nullable=False)
    mountain_range: Mapped[str] = mapped_column(String(100), nullable=False)
    trail_type: Mapped[TrailRole] = mapped_column(Enum(TrailRole, name="trail_type"),nullable=False)
    length_km: Mapped[Decimal] = mapped_column(Numeric(6,2),nullable=False)
    total_ascent_m: Mapped[Integer] = mapped_column(Integer, nullable=False)
    highest_point_m: Mapped[Integer] = mapped_column(Integer, nullable=False)
    highest_point_latitude: Mapped[Decimal] = mapped_column(Numeric(9,6),nullable=True)
    highest_point_longitude: Mapped[Decimal] = mapped_column(Numeric(9,6),nullable=True)
    recommended_season: Mapped[Season] = mapped_column(Enum(Season, name="season"),nullable=True)
    start_time_of_day: Mapped[TimeOfDay] = mapped_column(Enum(TimeOfDay, name="time_of_day"),nullable=True)
    estimated_duration_min: Mapped[Integer] = mapped_column(Integer, nullable=True)
    difficulty: Mapped[Difficulty] = mapped_column(Enum(Difficulty, name="difficulty"),nullable=False)
    recommended_group_size: Mapped[Optional[int]] = mapped_column(SmallInteger, nullable=True)
    required_equipment: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    route_description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    image_id: Mapped[str] = mapped_column(String(255), nullable=True)
    tags: Mapped[list["Tag"]] = relationship("Tag", secondary=association_table)

    def __repr__(self) -> str:
        return (
            f"<Trail id={self.id} user_id={self.user_id} name={self.name!r} "
            f"mountain_range={self.mountain_range!r} trail_type={self.trail_type.value} "
            f"length_km={self.length_km} total_ascent_m={self.total_ascent_m} "
            f"highest_point_m={self.highest_point_m} "
            f"latitude={self.highest_point_latitude} longitude={self.highest_point_longitude} "
            f"season={self.recommended_season.value if self.recommended_season else None} "
            f"time_of_day={self.start_time_of_day.value if self.start_time_of_day else None} "
            f"duration_min={self.estimated_duration_min} difficulty={self.difficulty.value} "
            f"group_size={self.recommended_group_size} "
            f"equipment={self.required_equipment!r} description={self.route_description!r} "
            f"image_id={self.image_id!r}>"
        )