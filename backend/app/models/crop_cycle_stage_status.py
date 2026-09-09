from sqlalchemy import Column, Integer, String, ForeignKey

from app.db.database import Base


class CropCycleStageStatus(Base):

    __tablename__ = "crop_cycle_stage_status"

    id = Column(Integer, primary_key=True, index=True)

    crop_cycle_id = Column(Integer, ForeignKey("crop_cycles.id"))

    current_stage = Column(String)

    current_day = Column(Integer)