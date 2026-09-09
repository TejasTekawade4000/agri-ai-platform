from sqlalchemy.orm import Session

from app.models.device_master import (
    DeviceMaster
)


def get_device_id_from_imei(
    db: Session,
    imei: str
):

    device = db.query(
        DeviceMaster
    ).filter(
        DeviceMaster.imei == imei
    ).first()

    if not device:
        return None

    return device.id