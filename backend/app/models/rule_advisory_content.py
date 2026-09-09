from sqlalchemy import (
    Column,
    Integer,
    String,
    Text,
    DateTime,
    ForeignKey,
    UniqueConstraint
)

from sqlalchemy.sql import func

from app.db.database import Base


class RuleAdvisoryContent(Base):

    __tablename__ = "rule_advisory_content"

    id = Column(
        Integer,
        primary_key=True,
        index=True
    )

    rule_id = Column(
        Integer,
        ForeignKey(
            "rules.id",
            ondelete="CASCADE"
        ),
        nullable=False
    )

    language = Column(
        String(10),
        nullable=False,
        default="en"
    )

    title = Column(
        String(255),
        nullable=False
    )

    summary = Column(Text)

    description = Column(Text)

    recommended_action = Column(Text)

    avoid_action = Column(Text)

    why_it_matters = Column(Text)

    created_at = Column(
        DateTime,
        server_default=func.now()
    )

    updated_at = Column(
        DateTime,
        server_default=func.now(),
        onupdate=func.now()
    )

    __table_args__ = (
        UniqueConstraint(
            "rule_id",
            "language",
            name="uq_rule_advisory_language"
        ),
    )
