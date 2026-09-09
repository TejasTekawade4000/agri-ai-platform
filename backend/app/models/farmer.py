from sqlalchemy import Column, Integer, String

from app.db.database import Base


class Farmer(Base):

    __tablename__ = "farmers"

    id = Column(Integer, primary_key=True, index=True)

    name = Column(String)

    phone = Column(String)