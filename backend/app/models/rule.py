from sqlalchemy import (
    Column,
    Integer,
    String,
    Boolean,
    ForeignKey
)

from app.db.database import Base


class Rule(Base):

    __tablename__ = "rules"

    id = Column(
        Integer,
        primary_key=True,
        index=True
    )

    name = Column(String, nullable=False)

    rule_code = Column(String)

    description = Column(String)

    applicable_stage = Column(String)
    
    crop_id = Column(
        Integer,
        ForeignKey("crops.id")
    )

    category_id = Column(
        Integer,
        ForeignKey("rule_categories.id")
    )

    severity_id = Column(
        Integer,
        ForeignKey("severity_levels.id")
    )

    # ==================================================
    # LIFECYCLE FILTERING
    # ==================================================

    stage_name = Column(String)

    min_day = Column(Integer)

    max_day = Column(Integer)

    # ==================================================

    is_active = Column(Boolean)