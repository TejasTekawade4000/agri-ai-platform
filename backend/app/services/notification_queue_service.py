from app.models.alert import Alert
from app.models.advisory import Advisory

def get_unread_count(db):

    unread_count = (

        db.query(Alert)

        .filter(
            Alert.is_read == False
        )

        .count()
    )

    return {

        "unread": unread_count
    }

def get_notifications(db):

    alerts = (

        db.query(Alert)

        .order_by(
            Alert.created_at.desc()
        )

        .limit(100)

        .all()
    )

    notifications = []

    for alert in alerts:

        message = ""

        if alert.advisory_id:

            advisory = db.query(
                Advisory
            ).filter(
                Advisory.id == alert.advisory_id
            ).first()

            if advisory:

                message = advisory.message

        notifications.append({

            "alert_id": alert.id,

            "message": message,

            "is_read": alert.is_read,

            "created_at": alert.created_at
        })

    return notifications

def mark_notification_read(
    db,
    alert_id
):

    alert = db.query(
        Alert
    ).filter(
        Alert.id == alert_id
    ).first()

    if not alert:

        return {
            "status": "error",
            "message": "Alert not found"
        }

    alert.is_read = True

    db.commit()

    return {
        "status": "success",
        "alert_id": alert_id
    }

def mark_all_notifications_read(db):

    alerts = (

        db.query(Alert)

        .filter(
            Alert.is_read == False
        )

        .all()
    )

    count = 0

    for alert in alerts:

        alert.is_read = True

        count += 1

    db.commit()

    return {

        "status": "success",

        "updated": count
    }

def get_notification_summary(db):

    total = db.query(
        Alert
    ).count()

    unread = (

        db.query(Alert)

        .filter(
            Alert.is_read == False
        )

        .count()
    )

    read = total - unread

    return {

        "total": total,

        "read": read,

        "unread": unread
    }