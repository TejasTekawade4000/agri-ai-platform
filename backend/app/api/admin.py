from fastapi import APIRouter

from app.db.session import SessionLocal

from app.services.decision_service import (
    get_decision_payload
)

import logging

logger = logging.getLogger(__name__)

from app.services.admin_analytics_service import (
    get_alert_analytics,
    get_alert_trends
)

router = APIRouter(
    prefix="/admin",
    tags=["Admin"]
)


# ==================================================
# DEVICE HEALTH
# ==================================================

@router.get("/device-health")
def get_device_health():

    db = SessionLocal()

    try:

        payload = get_decision_payload(
            db=db,
            device_id=1,
            enable_dev_overrides=True
        )

        return {

            "status": (
                "OFFLINE"
                if payload["device_health"]
                else "ONLINE"
            ),

            "warnings": payload["device_health"]
        }

    finally:

        db.close()


# ==================================================
# SENSOR QUALITY
# ==================================================

@router.get("/sensor-quality")
def get_sensor_quality():

    db = SessionLocal()

    try:

        payload = get_decision_payload(
            db=db,
            device_id=1,
            enable_dev_overrides=True
        )

        return payload["sensor_quality"]

    finally:

        db.close()


# ==================================================
# RULE SUMMARY
# ==================================================

@router.get("/rules")
def get_rule_summary():

    logger.info("GET /admin/rules")
    
    db = SessionLocal()

    try:

        payload = get_decision_payload(
            db=db,
            device_id=1,
            enable_dev_overrides=True
        )

        rules = payload["triggered_rules"]

        return {

            "triggered_count": len(rules),

            "critical": len(
                payload["rule_summary"]["critical"]
            ),

            "high": len(
                payload["rule_summary"]["high"]
            ),

            "medium": len(
                payload["rule_summary"]["medium"]
            ),

            "low": len(
                payload["rule_summary"]["low"]
            ),

            "active_rules": [

                r["rule_code"]

                for r in rules
            ]
        }

    finally:

        db.close()

# ==================================================
# RULE DETAILS
# ==================================================

@router.get("/rules/details")
def get_rule_details():

    db = SessionLocal()

    try:

        payload = get_decision_payload(
            db=db,
            device_id=1,
            enable_dev_overrides=True
        )

        return payload["triggered_rules"]

    finally:

        db.close()

@router.get("/alert-analytics")
def alert_analytics():

    db = SessionLocal()

    try:

        return get_alert_analytics(
            db
        )

    finally:

        db.close()

@router.get("/alert-trends")
def alert_trends():

    db = SessionLocal()

    try:

        return get_alert_trends(
            db
        )

    finally:

        db.close()