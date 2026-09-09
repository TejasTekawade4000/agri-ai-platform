from sqlalchemy import Column, Integer, String

from app.db.database import Base


class SeverityLevel(Base):

    __tablename__ = "severity_levels"

    id = Column(Integer, primary_key=True, index=True)

    level = Column(String, unique=True, nullable=False)

    description = Column(String)