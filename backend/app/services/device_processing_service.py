from sqlalchemy.orm import Session

from app.services.decision_service import get_decision_payload


def process_device(
    db: Session,
    device_id: int
):
    """
    Processes one device.

    Used by:
        - REST API
        - DB Writer
        - Future Scheduler
        - Future MQTT Consumer
    """

    return get_decision_payload(

        db=db,

        device_id=device_id,

        enable_dev_overrides=False
    )