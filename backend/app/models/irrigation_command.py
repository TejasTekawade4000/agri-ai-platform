from sqlalchemy import (
    Column,
    BigInteger,
    Integer,
    SmallInteger,
    String,
    Text,
    DateTime,
    ForeignKey
)

from sqlalchemy.sql import func

from app.db.database import Base


class IrrigationCommand(Base):

    __tablename__ = "irrigation_commands"

    id = Column(
        BigInteger,
        primary_key=True
    )

    command_uuid = Column(
        String(64),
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
        Integer
    )

    device_id = Column(
        Integer,
        ForeignKey("device_master.id"),
        nullable=False
    )

    imei = Column(
        String(32),
        nullable=False
    )

    actuator = Column(
        String(32),
        nullable=False
    )

    requested_state = Column(
        SmallInteger,
        nullable=False
    )

    previous_state = Column(
        SmallInteger
    )

    mqtt_topic = Column(
        String(255),
        nullable=False,
        default="command"
    )

    mqtt_payload = Column(
        Text
    )

    status = Column(
        String(32),
        nullable=False,
        default="pending"
    )

    requested_at = Column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now()
    )

    published_at = Column(
        DateTime(timezone=True)
    )

    confirmed_at = Column(
        DateTime(timezone=True)
    )

    failed_at = Column(
        DateTime(timezone=True)
    )

    failure_reason = Column(
        Text
    )
