from sqlalchemy import Column, ForeignKey, Integer, Table

from Models.userModel import Base

association_table = Table(
    'trail_tags',
    Base.metadata,
    Column('trail_id', Integer, ForeignKey('trails.id', ondelete="CASCADE"), primary_key=True),
    Column('tag_id', Integer, ForeignKey('tags.id', ondelete="CASCADE"), primary_key=True)
)


