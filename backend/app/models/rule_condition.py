from sqlalchemy import (
    Column,
    Integer,
    String,
    Float,
    ForeignKey
)

from app.db.database import Base


class RuleCondition(Base):

    __tablename__ = "rule_conditions"

    id = Column(Integer, primary_key=True, index=True)

    rule_id = Column(Integer, ForeignKey("rules.id"))

    parameter_name = Column(String)

    operator = Column(String)

    threshold_value = Column(Float)