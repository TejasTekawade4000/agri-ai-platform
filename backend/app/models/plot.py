from sqlalchemy import Column, Integer, String, Float, ForeignKey

from app.db.database import Base


class Plot(Base):

    __tablename__ = "plots"

    id = Column(Integer, primary_key=True, index=True)

    farm_id = Column(Integer, ForeignKey("farms.id"))

    plot_name = Column(String, nullable=False)

    area_acres = Column(Float)

    soil_type = Column(String)

    irrigation_type = Column(String)