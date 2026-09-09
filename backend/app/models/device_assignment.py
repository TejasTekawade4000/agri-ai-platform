from sqlalchemy import Column, Integer, ForeignKey

from app.db.database import Base


class DeviceAssignment(Base):

    __tablename__ = "device_assignments"

    id = Column(Integer, primary_key=True, index=True)

    device_id = Column(Integer, ForeignKey("device_master.id"))

    farmer_id = Column(Integer, ForeignKey("farmers.id"))

    farm_id = Column(Integer, ForeignKey("farms.id"))

    plot_id = Column(Integer, ForeignKey("plots.id"))