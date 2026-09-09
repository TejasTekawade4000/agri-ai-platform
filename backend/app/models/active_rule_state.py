from sqlalchemy import (
    Column,
    Integer,
    Boolean,
    DateTime,
    ForeignKey,
    UniqueConstraint
)

from datetime import datetime
from app.db.database import Base


class ActiveRuleState(Base):

    __tablename__ = "active_rule_states"

    __table_args__ = (
        UniqueConstraint(
            "rule_id",
            "plot_id",
            name="uq_active_rule_states_rule_plot"
        ),
    )

    id = Column(
        Integer,
        primary_key=True
    )

    rule_id = Column(
        Integer,
        ForeignKey("rules.id"),
        nullable=False
    )

    plot_id = Column(
        Integer,
        nullable=False
    )

    is_active = Column(
        Boolean,
        default=True
    )

    activated_at = Column(
        DateTime,
        default=datetime.utcnow
    )
