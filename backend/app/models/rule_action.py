from sqlalchemy import (
    Column,
    Integer,
    String,
    ForeignKey
)

from app.db.database import Base


class RuleAction(Base):

    __tablename__ = "rule_actions"

    id = Column(Integer, primary_key=True, index=True)

    rule_id = Column(Integer, ForeignKey("rules.id"))

    action_type = Column(String)

    action_message = Column(String)