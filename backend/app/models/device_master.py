from sqlalchemy import Column, Integer, String, Boolean

from app.db.database import Base


class DeviceMaster(Base):

    __tablename__ = "device_master"

    id = Column(Integer, primary_key=True, index=True)

    imei = Column(String, unique=True, nullable=False)

    serial_number = Column(String)

    firmware_version = Column(String)

    device_type = Column(String)

    is_active = Column(Boolean, default=True)