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

    id = Column(
        Integer,
        primary_key=True,
        index=True
    )

    rule_id = Column(
        Integer,
        ForeignKey("rules.id")
    )

    parameter_name = Column(String)

    operator = Column(String)

    # OLD SUPPORT

    threshold_value = Column(Float)

    # NEW RANGE SUPPORT

    value_1 = Column(Float)

    value_2 = Column(Float)

    duration_hours = Column(Integer)

    condition_group = Column(String)

    text_value = Column(String)