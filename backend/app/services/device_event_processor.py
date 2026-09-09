from sqlalchemy.orm import Session

from app.services.decision_service import (
    get_decision_payload
)

def process_sensor_update(
    db: Session,
    device_id: int
):
    return get_decision_payload(
        db=db,
        device_id=device_id,
        enable_dev_overrides=False
    )