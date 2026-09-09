from sqlalchemy import Column, Integer, String

from app.db.database import Base


class ParameterMaster(Base):

    __tablename__ = "parameter_master"

    id = Column(Integer, primary_key=True, index=True)

    parameter_name = Column(String, unique=True, nullable=False)

    unit = Column(String)

    description = Column(String)