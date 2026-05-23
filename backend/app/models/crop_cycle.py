from sqlalchemy import Column, Integer, String, Date, ForeignKey

from app.db.database import Base


class CropCycle(Base):

    __tablename__ = "crop_cycles"

    id = Column(Integer, primary_key=True, index=True)

    plot_id = Column(Integer, ForeignKey("plots.id"))

    crop_id = Column(Integer, ForeignKey("crops.id"))

    sowing_date = Column(Date)

    expected_harvest_date = Column(Date)

    status = Column(String, default="active")