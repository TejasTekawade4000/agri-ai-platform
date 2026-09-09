from sqlalchemy import (
    Column,
    Integer,
    String,
    Boolean
)

from app.db.database import Base


class User(Base):

    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)

    username = Column(String, unique=True, nullable=False)

    password_hash = Column(String, nullable=False)

    role = Column(String, default="farmer")

    farmer_id = Column(Integer)

    is_active = Column(Boolean, default=True)