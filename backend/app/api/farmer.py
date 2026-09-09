from fastapi import APIRouter

from app.db.session import SessionLocal

from app.services.alert_history_service import (
    get_alert_history
)

import logging

logger = logging.getLogger(__name__)

from app.services.notification_service import (
    get_unread_count,
    get_notifications,
    mark_notification_read,
    mark_all_notifications_read,
    get_notification_summary
)

from app.services.decision_service import (
    get_decision_payload
)

router = APIRouter(
    prefix="/farmer",
    tags=["Farmer"]
)

@router.get("/alerts")
def get_farmer_alerts():

    db = SessionLocal()

    try:

        payload = get_decision_payload(

            db=db,

            device_id=1,

            enable_dev_overrides=True
        )

        return payload["final_decision"]

    finally:

        db.close()


@router.get("/actions")
def get_farmer_actions():

    logger.info("GET /farmer/actions called")
    
    db = SessionLocal()

    try:

        payload = get_decision_payload(

            db=db,

            device_id=1,

            enable_dev_overrides=True
        )
        print(payload["farmer_actions"])

        return payload["farmer_actions"]

    finally:

        db.close()

@router.get("/device-status")
def get_device_status():

    db = SessionLocal()

    try:

        payload = get_decision_payload(

            db=db,

            device_id=1,

            enable_dev_overrides=True
        )

        health = payload["device_health"]

        if not health:

            return {

                "status": "ONLINE"
            }

        if any(

            "OFFLINE" in item

            for item in health
        ):

            return {

                "status": "OFFLINE"
            }

        return {

            "status": "WARNING"
        }

    finally:

        db.close()

@router.get("/alert-history")
def alert_history(

    days: int = None,

    severity: str = None,

    limit: int = 100
):

    db = SessionLocal()

    try:

        return get_alert_history(

            db=db,

            limit=limit,

            days=days,

            severity=severity
        )

    finally:

        db.close()

# ==========================================
# UNREAD NOTIFICATION COUNT
# ==========================================

@router.get("/unread-count")
def unread_count():

    db = SessionLocal()

    try:

        return get_unread_count(
            db
        )

    finally:

        db.close()

# ==========================================
# NOTIFICATION INBOX
# ==========================================

@router.get("/notifications")
def notifications():

    db = SessionLocal()

    try:

        return get_notifications(
            db
        )

    finally:

        db.close()

# ==========================================
# MARK NOTIFICATION READ
# ==========================================

@router.post(
    "/notifications/read/{alert_id}"
)
def read_notification(
    alert_id: int
):

    db = SessionLocal()

    try:

        return mark_notification_read(
            db,
            alert_id
        )

    finally:

        db.close()

# ==========================================
# MARK ALL NOTIFICATIONS READ
# ==========================================

@router.post(
    "/notifications/read-all"
)
def read_all_notifications():

    db = SessionLocal()

    try:

        return mark_all_notifications_read(
            db
        )

    finally:

        db.close()

# ==========================================
# NOTIFICATION SUMMARY
# ==========================================

@router.get(
    "/notifications/summary"
)
def notification_summary():

    db = SessionLocal()

    try:

        return get_notification_summary(
            db
        )

    finally:

        db.close()