from sqlalchemy import Column
from sqlalchemy import DateTime
from sqlalchemy import String

from app.db.database import Base


class IoTSensorData(Base):

    __tablename__ = "iot_sensor_data"

    time = Column(
        DateTime(timezone=True),
        primary_key=True
    )

    imei = Column(
        String,
        primary_key=True
    )

    sensor = Column(
        String,
        primary_key=True
    )

    value = Column(String)
