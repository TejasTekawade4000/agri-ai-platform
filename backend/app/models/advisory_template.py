from sqlalchemy import (
    Column,
    Integer,
    String
)

from app.db.database import Base


class AdvisoryTemplate(Base):

    __tablename__ = "advisory_templates"

    id = Column(Integer, primary_key=True, index=True)

    event_type = Column(String)

    title_template = Column(String)

    message_template = Column(String)