from sqlalchemy import (
    Column,
    Integer,
    String,
    DateTime,
    ForeignKey
)

from datetime import datetime
from sqlalchemy import String
from app.db.database import Base


class Event(Base):

    __tablename__ = "events"

    id = Column(Integer, primary_key=True, index=True)

    rule_id = Column(Integer, ForeignKey("rules.id"))

    plot_id = Column(Integer)

    severity = Column(String)

    event_type = Column(String)

    message = Column(String)

    created_at = Column(DateTime, default=datetime.utcnow)

    status = Column(
        String,
        default="active"
    )