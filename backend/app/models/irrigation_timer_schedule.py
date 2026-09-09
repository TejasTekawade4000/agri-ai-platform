
from sqlalchemy import (
    Column,
    BigInteger,
    Integer,
    String,
    Boolean,
    Date,
    DateTime,
    Time,
    ForeignKey
)

from sqlalchemy.sql import func

from app.db.database import Base


class IrrigationTimerSchedule(Base):

    __tablename__ = "irrigation_timer_schedules"

    id = Column(
        BigInteger,
        primary_key=True
    )

    device_id = Column(
        Integer,
        ForeignKey("device_master.id"),
        nullable=False,
        unique=True
    )

    farmer_id = Column(
        Integer,
        nullable=False
    )

    farm_id = Column(
        Integer
    )

    plot_id = Column(
        Integer,
        nullable=False
    )

    imei = Column(
        String(32),
        nullable=False
    )

    start_time = Column(
        Time,
        nullable=False
    )

    duration_minutes = Column(
        Integer,
        nullable=False
    )

    days_of_week = Column(
        String(32),
        nullable=False,
        default="0,1,2,3,4,5,6"
    )

    enabled = Column(
        Boolean,
        nullable=False,
        default=True
    )

    last_started_on = Column(
        Date
    )

    active_until = Column(
        DateTime(timezone=True)
    )

    created_at = Column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now()
    )

    updated_at = Column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        onupdate=func.now()
    )
