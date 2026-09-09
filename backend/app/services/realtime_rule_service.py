from app.services.decision_service import (
    get_decision_payload
)

import logging

from app.services.decision_service import (
    get_decision_payload
)

logger = logging.getLogger(__name__)


def process_device_update(
    db,
    device_id
):
    """
    Runs whenever new sensor data arrives.

    Future:
    - push websocket updates
    - push notifications
    - sms
    - whatsapp

    Current:
    - execute rule engine
    """

    result = get_decision_payload(
        db=db,
        device_id=device_id,
        enable_dev_overrides=False
    )

    return result

def process_device_update(
    db,
    device_id
):

    logger.info(
        f"Processing device update "
        f"device_id={device_id}"
    )

    result = get_decision_payload(
        db=db,
        device_id=device_id,
        enable_dev_overrides=False
    )

    logger.info(
        f"Rule processing completed "
        f"device_id={device_id}"
    )

    return result