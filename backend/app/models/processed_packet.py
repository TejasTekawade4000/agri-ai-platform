from sqlalchemy import Column
from sqlalchemy import Integer
from sqlalchemy import DateTime
from sqlalchemy import UniqueConstraint
from sqlalchemy.sql import func

from app.db.database import Base


class ProcessedPacket(Base):

    __tablename__ = "processed_packets"

    id = Column(
        Integer,
        primary_key=True,
        index=True
    )

    device_id = Column(
        Integer,
        nullable=False
    )

    packet_timestamp = Column(
        DateTime,
        nullable=False
    )

    processed_at = Column(
        DateTime,
        server_default=func.now()
    )

    __table_args__ = (

        UniqueConstraint(

            "device_id",

            "packet_timestamp",

            name="uq_processed_packet"

        ),

    )