from sqlalchemy import (
    Column,
    Integer,
    String,
    DateTime
)

from datetime import datetime

from app.db.database import Base


class NotificationDeliveryLog(Base):

    __tablename__ = "notification_delivery_logs"

    id = Column(Integer, primary_key=True, index=True)

    queue_id = Column(Integer)

    delivery_status = Column(String)

    delivery_message = Column(String)

    created_at = Column(DateTime, default=datetime.utcnow)