from sqlalchemy.orm import Session

from app.models.device_master import DeviceMaster


class DeviceLookupService:

    def __init__(
        self,
        db: Session
    ):
        self.db = db

    def get_device_by_imei(
        self,
        imei: str
    ):

        return (

            self.db.query(DeviceMaster)

            .filter(
                DeviceMaster.imei == imei
            )

            .first()
        )

    def get_device_id(
        self,
        imei: str
    ):

        device = self.get_device_by_imei(
            imei
        )

        if not device:

            return None

        return device.id