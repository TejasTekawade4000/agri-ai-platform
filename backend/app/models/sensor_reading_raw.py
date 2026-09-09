from sqlalchemy import Column, Integer, String, DateTime
from sqlalchemy.dialects.postgresql import JSON

from app.db.database import Base


class SensorReadingRaw(Base):

    __tablename__ = "sensor_readings_raw"

    id = Column(Integer, primary_key=True, index=True)

    imei = Column(String, nullable=False)

    payload = Column(JSON)

    received_at = Column(DateTime)