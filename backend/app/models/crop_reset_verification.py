from sqlalchemy import (
    Column,
    BigInteger,
    Integer,
    String,
    Text,
    Boolean,
    DateTime,
    ForeignKey
)

from sqlalchemy.sql import func

from app.db.database import Base


class CropResetVerification(Base):

    __tablename__ = (
        "crop_reset_verifications"
    )

    id = Column(
        BigInteger,
        primary_key=True
    )

    challenge_uuid = Column(
        String(64),
        nullable=False,
        unique=True
    )

    farmer_id = Column(
        Integer,
        nullable=False
    )

    plot_id = Column(
        Integer,
        nullable=False
    )

    crop_cycle_id = Column(
        Integer,
        ForeignKey("crop_cycles.id"),
        nullable=False
    )

    otp_hash = Column(
        String(255),
        nullable=False
    )

    purpose = Column(
        String(50),
        nullable=False,
        default="CROP_RESET"
    )

    reason = Column(
        Text
    )

    expires_at = Column(
        DateTime(timezone=True),
        nullable=False
    )

    attempt_count = Column(
        Integer,
        default=0
    )

    max_attempts = Column(
        Integer,
        default=5
    )

    is_verified = Column(
        Boolean,
        default=False
    )

    used_at = Column(
        DateTime(timezone=True)
    )

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )
