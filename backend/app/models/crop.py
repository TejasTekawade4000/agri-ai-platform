from sqlalchemy import Column, Integer, String, Boolean

from app.db.database import Base


class Crop(Base):

    __tablename__ = "crops"

    id = Column(Integer, primary_key=True, index=True)

    name = Column(String, unique=True, nullable=False)

    scientific_name = Column(String)

    description = Column(String)

    is_active = Column(Boolean, default=True)