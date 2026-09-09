from sqlalchemy import Column, Integer, String, ForeignKey

from app.db.database import Base


class Farm(Base):

    __tablename__ = "farms"

    id = Column(Integer, primary_key=True, index=True)

    farmer_id = Column(Integer, ForeignKey("farmers.id"))

    farm_name = Column(String, nullable=False)

    village = Column(String)

    district = Column(String)

    state = Column(String)