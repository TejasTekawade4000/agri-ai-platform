from sqlalchemy import (
    Column,
    Integer,
    String,
    DateTime
)

from datetime import datetime

from app.db.database import Base


class EventLog(Base):

    __tablename__ = "event_logs"

    id = Column(Integer, primary_key=True, index=True)

    event_id = Column(Integer)

    status = Column(String)

    log_message = Column(String)

    created_at = Column(DateTime, default=datetime.utcnow)