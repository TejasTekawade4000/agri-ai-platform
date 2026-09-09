from app.models.alert import Alert

from app.models.notification_queue import NotificationQueue

from app.notification_engine.realtime_alert_service import broadcast_alert


def get_existing_alert(
    db,
    advisory_id,
    farmer_id
):

    existing_alert = db.query(Alert).filter(
        Alert.advisory_id == advisory_id,
        Alert.farmer_id == farmer_id,
        Alert.is_read == False
    ).first()

    return existing_alert


def create_alert(
    db,
    farmer_id,
    advisory
):

    existing_alert = get_existing_alert(
        db,
        advisory.id,
        farmer_id
    )

    if existing_alert:

        return existing_alert

    alert = Alert(
        farmer_id=farmer_id,
        advisory_id=advisory.id,
        title=advisory.title,
        message=advisory.message
    )

    db.add(alert)

    db.commit()

    db.refresh(alert)

    queue = NotificationQueue(
        notification_type="mobile_push",
        recipient_id=farmer_id,
        payload=advisory.message
    )

    db.add(queue)

    db.commit()

    # REALTIME ALERT BROADCAST

    broadcast_alert(alert)

    return alert