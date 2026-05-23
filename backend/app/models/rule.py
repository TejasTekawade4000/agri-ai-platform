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

    id = Column(Integer, primary_key=True, index=True)

    name = Column(String, nullable=False)

    description = Column(String)

    crop_id = Column(Integer, ForeignKey("crops.id"))

    category_id = Column(Integer, ForeignKey("rule_categories.id"))

    severity_id = Column(Integer, ForeignKey("severity_levels.id"))

    is_active = Column(Boolean, default=True)