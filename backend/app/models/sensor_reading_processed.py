from sqlalchemy import (
    Column,
    Integer,
    Float,
    String,
    DateTime,
    ForeignKey
)

from app.db.database import Base


class SensorReadingProcessed(Base):

    __tablename__ = "sensor_readings_processed"

    id = Column(
        Integer,
        primary_key=True,
        index=True
    )

    device_id = Column(
        Integer,
        ForeignKey("device_master.id")
    )

    plot_id = Column(
        Integer,
        ForeignKey("plots.id")
    )

    parameter_name = Column(String)

    # OLD COLUMN
    # KEEP TEMPORARILY FOR SAFE MIGRATION
    parameter_value = Column(Float)

    # NEW GENERIC VALUE COLUMNS

    numeric_value = Column(Float)

    text_value = Column(String)

    recorded_at = Column(DateTime)