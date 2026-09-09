from sqlalchemy import (
    Column,
    Integer,
    String,
    DateTime
)

from datetime import datetime

from app.db.database import Base


class NotificationQueue(Base):

    __tablename__ = "notification_queue"

    id = Column(Integer, primary_key=True, index=True)

    notification_type = Column(String)

    recipient_id = Column(Integer)

    payload = Column(String)

    status = Column(String, default="pending")

    created_at = Column(DateTime, default=datetime.utcnow)