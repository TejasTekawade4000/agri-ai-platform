from sqlalchemy import Column
from sqlalchemy import Integer
from sqlalchemy import String
from sqlalchemy import Boolean
from sqlalchemy import Text
from sqlalchemy import DateTime

from sqlalchemy.sql import func

from app.db.database import Base


class RuleExecutionLog(Base):

    __tablename__ = "rule_execution_logs"

    id = Column(
        Integer,
        primary_key=True,
        index=True
    )

    device_id = Column(
        Integer
    )

    rule_id = Column(
        Integer
    )

    rule_code = Column(
        String
    )

    rule_name = Column(
        String
    )

    severity = Column(
        String
    )

    triggered = Column(
        Boolean
    )

    trigger_reason = Column(
        Text
    )

    created_at = Column(
        DateTime,
        server_default=func.now()
    )