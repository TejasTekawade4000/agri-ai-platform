from datetime import datetime

from fastapi import (
    APIRouter,
    Depends,
    Query
)

from sqlalchemy import text
from sqlalchemy.orm import Session


from app.db.session import get_db


from app.models.device_master import DeviceMaster
from app.models.device_assignment import DeviceAssignment

from app.models.rule import Rule
from app.models.rule_condition import RuleCondition
from app.models.rule_action import RuleAction
from app.models.active_rule_state import ActiveRuleState

from app.models.event import Event
from app.models.advisory import Advisory
from app.models.alert import Alert


from app.services.admin_analytics_service import (
    get_alert_analytics,
    get_alert_trends
)


# ============================================================
# ROUTER
# ============================================================

router = APIRouter(
    prefix="/admin",
    tags=["Admin V1"]
)


# ============================================================
# HELPERS
# ============================================================

SEVERITY_MAP = {
    1: "low",
    2: "medium",
    3: "high",
    4: "critical"
}


def get_age_minutes(timestamp):

    if timestamp is None:
        return None

    if timestamp.tzinfo is not None:

        now = datetime.now(
            timestamp.tzinfo
        )

    else:

        now = datetime.utcnow()

    age = (
        now - timestamp
    ).total_seconds() / 60

    return round(
        max(age, 0),
        2
    )


# ============================================================
# DEVICE HEALTH
# ============================================================

@router.get("/device-health")
def admin_device_health(
    db: Session = Depends(get_db)
):

    rows = (
        db.query(
            DeviceMaster,
            DeviceAssignment
        )
        .outerjoin(
            DeviceAssignment,
            DeviceAssignment.device_id
            == DeviceMaster.id
        )
        .order_by(
            DeviceMaster.id
        )
        .all()
    )

    devices = []

    for device, assignment in rows:

        last_seen = db.execute(
            text(
                """
                SELECT MAX(time)
                FROM iot_sensor_data
                WHERE imei = :imei
                """
            ),
            {
                "imei": device.imei
            }
        ).scalar()

        age_minutes = get_age_minutes(
            last_seen
        )

        # Weather station currently sends roughly
        # one packet/hour, therefore 120 minutes
        # gives reasonable operational tolerance.
        if not device.is_active:

            health_status = "INACTIVE"

        elif last_seen is None:

            health_status = "NO_DATA"

        elif age_minutes <= 120:

            health_status = "ONLINE"

        else:

            health_status = "OFFLINE"

        devices.append({

            "device_id":
                device.id,

            "imei":
                device.imei,

            "serial_number":
                device.serial_number,

            "firmware_version":
                device.firmware_version,

            "device_type":
                device.device_type,

            "is_active":
                device.is_active,

            "farmer_id":
                assignment.farmer_id
                if assignment
                else None,

            "farm_id":
                assignment.farm_id
                if assignment
                else None,

            "plot_id":
                assignment.plot_id
                if assignment
                else None,

            "last_seen":
                last_seen,

            "age_minutes":
                age_minutes,

            "status":
                health_status
        })

    return {

        "status":
            "success",

        "count":
            len(devices),

        "devices":
            devices
    }


# ============================================================
# SENSOR QUALITY
# ============================================================

@router.get("/sensor-quality")
def admin_sensor_quality(
    db: Session = Depends(get_db)
):

    devices = (
        db.query(
            DeviceMaster
        )
        .filter(
            DeviceMaster.is_active == True
        )
        .order_by(
            DeviceMaster.id
        )
        .all()
    )

    result = []

    for device in devices:

        last_seen = db.execute(
            text(
                """
                SELECT MAX(time)
                FROM iot_sensor_data
                WHERE imei = :imei
                """
            ),
            {
                "imei": device.imei
            }
        ).scalar()

        age_minutes = get_age_minutes(
            last_seen
        )

        sensor_count = 0

        sensors = []

        if last_seen is not None:

            sensor_rows = db.execute(
                text(
                    """
                    SELECT
                        sensor,
                        value
                    FROM iot_sensor_data
                    WHERE imei = :imei
                      AND time = :last_seen
                    ORDER BY sensor
                    """
                ),
                {
                    "imei":
                        device.imei,

                    "last_seen":
                        last_seen
                }
            ).fetchall()

            sensor_count = len(
                sensor_rows
            )

            sensors = [

                {
                    "sensor":
                        row.sensor,

                    "value":
                        row.value
                }

                for row in sensor_rows
            ]

        if last_seen is None:

            quality = "NO_DATA"

        elif age_minutes > 120:

            quality = "STALE"

        elif sensor_count == 0:

            quality = "BAD"

        else:

            quality = "GOOD"

        result.append({

            "device_id":
                device.id,

            "imei":
                device.imei,

            "device_type":
                device.device_type,

            "quality":
                quality,

            "last_seen":
                last_seen,

            "age_minutes":
                age_minutes,

            "sensor_count":
                sensor_count,

            "sensors":
                sensors
        })

    return {

        "status":
            "success",

        "count":
            len(result),

        "devices":
            result
    }


# ============================================================
# ALL RULES
# ============================================================

@router.get("/rules")
def admin_rules(
    db: Session = Depends(get_db)
):

    rules = (
        db.query(
            Rule
        )
        .order_by(
            Rule.id
        )
        .all()
    )

    result = []

    for rule in rules:

        result.append({

            "rule_id":
                rule.id,

            "rule_code":
                rule.rule_code,

            "name":
                rule.name,

            "description":
                rule.description,

            "applicable_stage":
                rule.applicable_stage,

            "stage_name":
                rule.stage_name,

            "crop_id":
                rule.crop_id,

            "category_id":
                rule.category_id,

            "severity_id":
                rule.severity_id,

            "severity":
                SEVERITY_MAP.get(
                    rule.severity_id,
                    "unknown"
                ),

            "min_day":
                rule.min_day,

            "max_day":
                rule.max_day,

            "is_active":
                rule.is_active
        })

    return {

        "status":
            "success",

        "count":
            len(result),

        "rules":
            result
    }


# ============================================================
# RULE DETAILS
# ============================================================

@router.get("/rules/details")
def admin_rule_details(
    db: Session = Depends(get_db)
):

    rules = (
        db.query(
            Rule
        )
        .order_by(
            Rule.id
        )
        .all()
    )

    result = []

    for rule in rules:

        conditions = (
            db.query(
                RuleCondition
            )
            .filter(
                RuleCondition.rule_id
                == rule.id
            )
            .order_by(
                RuleCondition.id
            )
            .all()
        )

        actions = (
            db.query(
                RuleAction
            )
            .filter(
                RuleAction.rule_id
                == rule.id
            )
            .order_by(
                RuleAction.id
            )
            .all()
        )

        result.append({

            "rule_id":
                rule.id,

            "rule_code":
                rule.rule_code,

            "name":
                rule.name,

            "description":
                rule.description,

            "is_active":
                rule.is_active,

            "severity_id":
                rule.severity_id,

            "severity":
                SEVERITY_MAP.get(
                    rule.severity_id,
                    "unknown"
                ),

            "applicable_stage":
                rule.applicable_stage,

            "stage_name":
                rule.stage_name,

            "min_day":
                rule.min_day,

            "max_day":
                rule.max_day,

            "conditions": [

                {
                    "condition_id":
                        condition.id,

                    "parameter_name":
                        condition.parameter_name,

                    "operator":
                        condition.operator,

                    "threshold_value":
                        condition.threshold_value,

                    "value_1":
                        condition.value_1,

                    "value_2":
                        condition.value_2,

                    "duration_hours":
                        condition.duration_hours,

                    "condition_group":
                        condition.condition_group,

                    "text_value":
                        condition.text_value
                }

                for condition
                in conditions
            ],

            "actions": [

                {
                    "action_id":
                        action.id,

                    "action_type":
                        action.action_type,

                    "action_message":
                        action.action_message
                }

                for action
                in actions
            ]
        })

    return {

        "status":
            "success",

        "count":
            len(result),

        "rules":
            result
    }


# ============================================================
# CURRENT ACTIVE RULE STATES
# ============================================================

@router.get("/rules/active")
def admin_active_rules(
    db: Session = Depends(get_db)
):

    rows = (
        db.query(
            ActiveRuleState,
            Rule
        )
        .join(
            Rule,
            Rule.id
            == ActiveRuleState.rule_id
        )
        .filter(
            ActiveRuleState.is_active
            == True
        )
        .order_by(
            ActiveRuleState.activated_at.desc()
        )
        .all()
    )

    result = []

    for state, rule in rows:

        actions = (
            db.query(
                RuleAction
            )
            .filter(
                RuleAction.rule_id
                == rule.id
            )
            .all()
        )

        result.append({

            "state_id":
                state.id,

            "rule_id":
                rule.id,

            "rule_code":
                rule.rule_code,

            "rule_name":
                rule.name,

            "severity_id":
                rule.severity_id,

            "severity":
                SEVERITY_MAP.get(
                    rule.severity_id,
                    "unknown"
                ),

            "is_active":
                state.is_active,

            "activated_at":
                state.activated_at,

            "actions": [

                {
                    "action_type":
                        action.action_type,

                    "message":
                        action.action_message
                }

                for action
                in actions
            ]
        })

    return {

        "status":
            "success",

        "count":
            len(result),

        "active_rules":
            result
    }


# ============================================================
# ADVISORIES
# ============================================================

@router.get("/advisories")
def admin_advisories(

    status: str | None = None,

    limit: int = Query(
        default=50,
        ge=1,
        le=200
    ),

    db: Session = Depends(get_db)
):

    query = (
        db.query(
            Advisory,
            Event,
            Rule
        )
        .join(
            Event,
            Event.id
            == Advisory.event_id
        )
        .join(
            Rule,
            Rule.id
            == Event.rule_id
        )
    )

    if status:

        query = query.filter(
            Advisory.status == status
        )

    rows = (
        query
        .order_by(
            Advisory.created_at.desc()
        )
        .limit(limit)
        .all()
    )

    result = []

    for advisory, event, rule in rows:

        result.append({

            "advisory_id":
                advisory.id,

            "event_id":
                advisory.event_id,

            "plot_id":
                advisory.plot_id,

            "rule_id":
                rule.id,

            "rule_code":
                rule.rule_code,

            "rule_name":
                rule.name,

            "advisory_type":
                advisory.advisory_type,

            "title":
                advisory.title,

            "message":
                advisory.message,

            "severity":
                event.severity,

            "event_status":
                event.status,

            "status":
                advisory.status,

            "created_at":
                advisory.created_at
        })

    return {

        "status":
            "success",

        "count":
            len(result),

        "advisories":
            result
    }


# ============================================================
# ALERTS
# ============================================================

@router.get("/alerts")
def admin_alerts(

    farmer_id: int | None = None,

    unread_only: bool = False,

    limit: int = Query(
        default=50,
        ge=1,
        le=200
    ),

    db: Session = Depends(get_db)
):

    query = (
        db.query(
            Alert,
            Advisory,
            Event,
            Rule
        )
        .join(
            Advisory,
            Advisory.id
            == Alert.advisory_id
        )
        .join(
            Event,
            Event.id
            == Advisory.event_id
        )
        .join(
            Rule,
            Rule.id
            == Event.rule_id
        )
    )

    if farmer_id is not None:

        query = query.filter(
            Alert.farmer_id
            == farmer_id
        )

    if unread_only:

        query = query.filter(
            Alert.is_read == False
        )

    rows = (
        query
        .order_by(
            Alert.created_at.desc()
        )
        .limit(limit)
        .all()
    )

    result = []

    for alert, advisory, event, rule in rows:

        result.append({

            "alert_id":
                alert.id,

            "farmer_id":
                alert.farmer_id,

            "advisory_id":
                alert.advisory_id,

            "event_id":
                event.id,

            "plot_id":
                event.plot_id,

            "rule_id":
                rule.id,

            "rule_code":
                rule.rule_code,

            "rule_name":
                rule.name,

            "severity":
                event.severity,

            "event_status":
                event.status,

            "title":
                alert.title
                or advisory.title,

            "message":
                alert.message
                or advisory.message,

            "is_read":
                alert.is_read,

            "created_at":
                alert.created_at
        })

    return {

        "status":
            "success",

        "count":
            len(result),

        "alerts":
            result
    }


# ============================================================
# ALERT ANALYTICS
# ============================================================

@router.get("/alert-analytics")
def admin_alert_analytics(
    db: Session = Depends(get_db)
):

    data = get_alert_analytics(
        db
    )

    return {

        "status":
            "success",

        "analytics":
            data
    }


# ============================================================
# ALERT TRENDS
# ============================================================

@router.get("/alert-trends")
def admin_alert_trends(
    db: Session = Depends(get_db)
):

    data = get_alert_trends(
        db
    )

    return {

        "status":
            "success",

        "trends":
            data
    }
