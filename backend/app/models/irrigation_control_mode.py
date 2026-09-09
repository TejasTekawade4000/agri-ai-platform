from sqlalchemy import (
    Column,
    BigInteger,
    Integer,
    String,
    DateTime,
    ForeignKey
)

from sqlalchemy.sql import func

from app.db.database import Base


class IrrigationControlMode(Base):

    __tablename__ = "irrigation_control_modes"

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
        Integer
    )

    mode = Column(
        String(20),
        nullable=False,
        default="manual"
    )

    updated_at = Column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now()
    )
