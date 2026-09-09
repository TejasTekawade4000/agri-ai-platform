from sqlalchemy import Column, Integer, String, ForeignKey

from app.db.database import Base


class CropStageTemplate(Base):

    __tablename__ = "crop_stage_templates"

    id = Column(Integer, primary_key=True, index=True)

    crop_id = Column(Integer, ForeignKey("crops.id"))

    stage_name = Column(String, nullable=False)

    start_day = Column(Integer)

    end_day = Column(Integer)