from sqlalchemy import (
    Column,
    Integer,
    String,
    DateTime,
    ForeignKey
)

from datetime import datetime

from app.db.database import Base


class Advisory(Base):

    __tablename__ = "advisories"

    id = Column(Integer, primary_key=True, index=True)

    event_id = Column(Integer, ForeignKey("events.id"))

    plot_id = Column(Integer)

    advisory_type = Column(String)

    title = Column(String)

    message = Column(String)

    status = Column(String, default="active")

    created_at = Column(DateTime, default=datetime.utcnow)