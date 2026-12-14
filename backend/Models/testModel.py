from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

class Base(DeclarativeBase):
    pass


class Test(Base):
    __tablename__ = "Test"

    id: Mapped[int] = mapped_column(primary_key=True)
    number: Mapped[int]