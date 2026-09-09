from sqlalchemy import (
    Column,
    Integer,
    String,
    SmallInteger,
    Float,
    DateTime
)

from app.db.database import Base


class IrrigationControllerTelemetry(Base):

    __tablename__ = (
        "irrigation_controller_telemetry"
    )

    event_time = Column(
        DateTime(timezone=True),
        primary_key=True
    )

    device_id = Column(
        Integer,
        nullable=False
    )

    imei = Column(
        String(32),
        primary_key=True
    )

    sequence_no = Column(
        Integer,
        primary_key=True
    )

    pump_a = Column(
        SmallInteger
    )

    dosing_a = Column(
        SmallInteger
    )

    dosing_b = Column(
        SmallInteger
    )

    valve_a = Column(
        SmallInteger
    )

    valve_b = Column(
        SmallInteger
    )

    valve_c = Column(
        SmallInteger
    )

    water_level = Column(
        Float
    )

    water_ph = Column(
        Float
    )

    water_ec = Column(
        Float
    )

    soil_moisture = Column(
        Float
    )

    soil_temperature = Column(
        Float
    )

    soil_ec = Column(
        Float
    )

    soil_ph = Column(
        Float
    )

    created_at = Column(
        DateTime(timezone=True)
    )
