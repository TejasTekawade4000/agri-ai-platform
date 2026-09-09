from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import desc, or_

from app.services.advisory_content_service import (
    enrich_farmer_item,
    normalize_language
)

from app.db.session import get_db

from app.models.farmer import Farmer
from app.models.farm import Farm
from app.models.plot import Plot
from app.models.crop import Crop
from app.models.crop_cycle import CropCycle
from app.models.crop_cycle_stage_status import CropCycleStageStatus
from app.models.device_master import DeviceMaster
from app.models.device_assignment import DeviceAssignment
from app.models.iot_sensor_data import IoTSensorData

from app.models.event import Event
from app.models.rule import Rule
from app.models.advisory import Advisory
from app.models.alert import Alert

from app.services.decision_service import get_decision_payload

from app.services.plot_context_service import (
    require_farmer_plot
)

from app.services.localization_service import (
    device_type_display_name,
    status_display_name,
    stage_display_name
)


router = APIRouter(
    prefix="/farmers",
    tags=["Farmer Platform"]
)


# ============================================================
# COMMON HELPERS
# ============================================================

def get_farmer(
    db: Session,
    farmer_id: int
):

    farmer = (
        db.query(Farmer)
        .filter(Farmer.id == farmer_id)
        .first()
    )

    if not farmer:

        raise HTTPException(
            status_code=404,
            detail="Farmer not found"
        )

    return farmer


def resolve_farmer_plot_id(
    db: Session,
    farmer_id: int,
    plot_id: int | None = None
):
    """
    Backward-compatible plot resolver.

    If plot_id is supplied, validate that it belongs to the farmer.
    If omitted, resolve the first assigned plot for the farmer.
    """

    get_farmer(
        db,
        farmer_id
    )

    if plot_id is not None:

        require_farmer_plot(
            db=db,
            farmer_id=farmer_id,
            plot_id=plot_id
        )

        return plot_id

    assignment = (
        db.query(DeviceAssignment)
        .filter(
            DeviceAssignment.farmer_id
            == farmer_id
        )
        .order_by(
            DeviceAssignment.id.asc()
        )
        .first()
    )

    if assignment is None or assignment.plot_id is None:

        raise HTTPException(
            status_code=404,
            detail="No plot assigned to farmer"
        )

    require_farmer_plot(
        db=db,
        farmer_id=farmer_id,
        plot_id=assignment.plot_id
    )

    return assignment.plot_id


def get_farmer_devices(
    db: Session,
    farmer_id: int,
    plot_id: int
):

    get_farmer(
        db,
        farmer_id
    )

    require_farmer_plot(
        db=db,
        farmer_id=farmer_id,
        plot_id=plot_id
    )

    assignments = (
        db.query(DeviceAssignment)
        .filter(
            DeviceAssignment.farmer_id
            == farmer_id,

            DeviceAssignment.plot_id
            == plot_id
        )
        .all()
    )

    devices = []

    for assignment in assignments:

        device = (
            db.query(DeviceMaster)
            .filter(
                DeviceMaster.id
                == assignment.device_id
            )
            .first()
        )

        if not device:
            continue

        devices.append({

            "device_id":
                device.id,

            "imei":
                device.imei,

            "device_type":
                device.device_type,

            "serial_number":
                device.serial_number,

            "firmware_version":
                device.firmware_version,

            "is_active":
                device.is_active,

            "farm_id":
                assignment.farm_id,

            "plot_id":
                assignment.plot_id

        })

    return devices


# ============================================================
# DEVICES
# ============================================================

@router.get(
    "/{farmer_id}/devices"
)
def get_devices(
    farmer_id: int,
    plot_id: int,
    lang: str = "en",
    db: Session = Depends(get_db)
):

    lang = normalize_language(
        lang
    )

    devices = get_farmer_devices(
        db,
        farmer_id,
        plot_id
    )

    response_devices = []

    for device in devices:

        item = dict(device)

        item["device_type_display"] = (
            device_type_display_name(
                device["device_type"],
                lang
            )
        )

        response_devices.append(
            item
        )

    return {

        "status":
            "success",

        "farmer_id":
            farmer_id,

        "plot_id":
            plot_id,

        "language":
            lang,

        "count":
            len(response_devices),

        "devices":
            response_devices
    }


# ============================================================
# DEVICE HEALTH
# ============================================================

@router.get(
    "/{farmer_id}/devices/health"
)
def get_device_health(
    farmer_id: int,
    plot_id: int,
    lang: str = "en",
    db: Session = Depends(get_db)
):

    lang = normalize_language(
        lang
    )

    devices = get_farmer_devices(
        db,
        farmer_id,
        plot_id
    )

    result = []

    now = datetime.now(
        timezone.utc
    )

    for device in devices:

        latest = (
            db.query(IoTSensorData)
            .filter(
                IoTSensorData.imei
                == device["imei"]
            )
            .order_by(
                desc(
                    IoTSensorData.time
                )
            )
            .first()
        )

        if not latest:

            status = "NO_DATA"

            result.append({

                "device_id":
                    device["device_id"],

                "device_type":
                    device["device_type"],

                "device_type_display":
                    device_type_display_name(
                        device["device_type"],
                        lang
                    ),

                "imei":
                    device["imei"],

                "plot_id":
                    plot_id,

                "status":
                    status,

                "status_display":
                    status_display_name(
                        status,
                        lang
                    ),

                "last_seen":
                    None,

                "age_minutes":
                    None

            })

            continue

        timestamp = latest.time

        if timestamp.tzinfo is None:

            timestamp = timestamp.replace(
                tzinfo=timezone.utc
            )

        age_minutes = (
            now - timestamp
        ).total_seconds() / 60

        if age_minutes < 70:

            status = "ONLINE"

        elif age_minutes < 120:

            status = "WARNING"

        else:

            status = "OFFLINE"

        result.append({

            "device_id":
                device["device_id"],

            "device_type":
                device["device_type"],

            "device_type_display":
                device_type_display_name(
                    device["device_type"],
                    lang
                ),

            "imei":
                device["imei"],

            "plot_id":
                plot_id,

            "status":
                status,

            "status_display":
                status_display_name(
                    status,
                    lang
                ),

            "last_seen":
                latest.time,

            "age_minutes":
                round(
                    age_minutes,
                    1
                )

        })

    return {

        "status":
            "success",

        "farmer_id":
            farmer_id,

        "plot_id":
            plot_id,

        "language":
            lang,

        "count":
            len(result),

        "devices":
            result
    }


# ============================================================
# CROP
# ============================================================

@router.get(
    "/{farmer_id}/crop"
)
def get_farmer_crop(
    farmer_id: int,
    plot_id: int,
    lang: str = "en",
    db: Session = Depends(get_db)
):

    lang = normalize_language(lang)

    get_farmer(
        db,
        farmer_id
    )

    plot = require_farmer_plot(
        db=db,
        farmer_id=farmer_id,
        plot_id=plot_id
    )

    farm = (
        db.query(Farm)
        .filter(
            Farm.id == plot.farm_id
        )
        .first()
    )

    cycle = (
        db.query(CropCycle)
        .filter(
            CropCycle.plot_id == plot_id,
            CropCycle.status == "active"
        )
        .order_by(
            CropCycle.id.desc()
        )
        .first()
    )

    if not cycle:

        return {
            "status":
                "success",

            "farmer_id":
                farmer_id,

            "plot_id":
                plot_id,

            "language":
                lang,

            "crop":
                None
        }

    crop = (
        db.query(Crop)
        .filter(
            Crop.id == cycle.crop_id
        )
        .first()
    )

    stage = (
        db.query(
            CropCycleStageStatus
        )
        .filter(
            CropCycleStageStatus.crop_cycle_id
            == cycle.id
        )
        .first()
    )

    current_stage = (
        stage.current_stage
        if stage
        else None
    )

    return {
        "status":
            "success",

        "farmer_id":
            farmer_id,

        "plot_id":
            plot_id,

        "language":
            lang,

        "crop": {
            "farm_id":
                farm.id
                if farm
                else None,

            "farm_name":
                farm.farm_name
                if farm
                else None,

            "plot_id":
                plot.id,

            "plot_name":
                plot.plot_name,

            "crop_cycle_id":
                cycle.id,

            "crop":
                crop.name
                if crop
                else None,

            "sowing_date":
                cycle.sowing_date,

            "expected_harvest_date":
                cycle.expected_harvest_date,

            "status":
                cycle.status,

            "status_display":
                status_display_name(
                    cycle.status,
                    lang
                ),

            "current_stage":
                current_stage,

            "current_stage_display":
                stage_display_name(
                    current_stage,
                    lang
                )
                if current_stage
                else None,

            "current_day":
                stage.current_day
                if stage
                else None
        }
    }


# ============================================================
# AI DECISION
# ============================================================

@router.get(
    "/{farmer_id}/decision"
)
def get_farmer_decision(
    farmer_id: int,
    plot_id: int | None = None,
    lang: str = "en",
    db: Session = Depends(get_db)
):

    plot_id = resolve_farmer_plot_id(
        db=db,
        farmer_id=farmer_id,
        plot_id=plot_id
    )

    lang = normalize_language(lang)

    devices = get_farmer_devices(
        db,
        farmer_id,
        plot_id
    )

    decisions = []

    for device in devices:

        try:

            payload = get_decision_payload(
                db=db,
                device_id=device["device_id"],
                enable_dev_overrides=False
            )

            final_decision = payload.get(
                "final_decision"
            )

            if isinstance(
                final_decision,
                dict
            ):

                final_decision = dict(
                    final_decision
                )

                rule_code = (
                    final_decision.get(
                        "reason_rule"
                    )
                )

                if rule_code:

                    rule = (
                        db.query(Rule)
                        .filter(
                            Rule.rule_code
                            == rule_code
                        )
                        .first()
                    )

                    if rule:

                        final_decision = enrich_farmer_item(
                            db=db,
                            rule_id=rule.id,
                            item=final_decision,
                            language=lang
                        )

                        if (
                            final_decision.get(
                                "content_available"
                            )
                            and final_decision.get(
                                "summary"
                            )
                        ):
                            final_decision["message"] = (
                                final_decision[
                                    "summary"
                                ]
                            )

            decisions.append({
                "device_id":
                    device["device_id"],

                "device_type":
                    device["device_type"],

                "imei":
                    device["imei"],

                "plot_id":
                    plot_id,

                "decision":
                    final_decision
            })

        except Exception as exc:

            decisions.append({
                "device_id":
                    device["device_id"],

                "device_type":
                    device["device_type"],

                "imei":
                    device["imei"],

                "plot_id":
                    plot_id,

                "decision":
                    None,

                "error":
                    str(exc)
            })

    return {
        "status":
            "success",

        "farmer_id":
            farmer_id,

        "plot_id":
            plot_id,

        "language":
            lang,

        "devices":
            decisions
    }


# ============================================================
# FARMER ACTIONS
# ============================================================

@router.get(
    "/{farmer_id}/actions"
)
def get_farmer_actions(
    farmer_id: int,
    plot_id: int | None = None,
    lang: str = "en",
    db: Session = Depends(get_db)
):

    plot_id = resolve_farmer_plot_id(
        db=db,
        farmer_id=farmer_id,
        plot_id=plot_id
    )

    lang = normalize_language(lang)

    devices = get_farmer_devices(
        db,
        farmer_id,
        plot_id
    )

    actions = []

    for device in devices:

        try:

            payload = get_decision_payload(
                db=db,
                device_id=device["device_id"],
                enable_dev_overrides=False
            )

            farmer_actions = payload.get(
                "farmer_actions",
                {}
            )

            if not isinstance(
                farmer_actions,
                dict
            ):
                continue

            for priority, priority_actions in farmer_actions.items():

                if not isinstance(
                    priority_actions,
                    list
                ):
                    continue

                for action_message in priority_actions:

                    if not isinstance(
                        action_message,
                        dict
                    ):
                        continue

                    rule_id = (
                        action_message.get(
                            "rule_id"
                        )
                    )

                    rule_code = (
                        action_message.get(
                            "rule_code"
                        )
                        or ""
                    ).upper()

                    device_type = (
                        device.get(
                            "device_type"
                        )
                        or ""
                    ).lower()

                    controller_rule = (
                        rule_code.startswith("SOIL-")
                        or rule_code == "STG2-ADV-02"
                    )

                    # WATER rules are temporarily excluded from
                    # farmer-facing actions until controller
                    # water pH/EC scaling is validated.
                    if rule_code.startswith("WATER-"):
                        continue

                    if (
                        "irrigation controller" in device_type
                        and not controller_rule
                    ):
                        continue

                    if (
                        "weather station" in device_type
                        and controller_rule
                    ):
                        continue

                    enriched_action = dict(
                        action_message
                    )

                    if rule_id is not None:

                        enriched_action = enrich_farmer_item(
                            db=db,
                            rule_id=rule_id,
                            item=enriched_action,
                            language=lang
                        )

                    actions.append({
                        "device_id":
                            device["device_id"],

                        "device_type":
                            device.get(
                                "device_type"
                            ),

                        "imei":
                            device["imei"],

                        "plot_id":
                            plot_id,

                        "priority":
                            priority,

                        "action":
                            enriched_action
                    })

        except Exception:
            continue

    return {
        "status":
            "success",

        "farmer_id":
            farmer_id,

        "plot_id":
            plot_id,

        "language":
            lang,

        "count":
            len(actions),

        "actions":
            actions
    }


# ============================================================
# ACTIVE ALERTS
# ============================================================

@router.get(
    "/{farmer_id}/alerts"
)
def get_active_alerts(
    farmer_id: int,
    plot_id: int | None = None,
    lang: str = "en",
    db: Session = Depends(get_db)
):

    plot_id = resolve_farmer_plot_id(
        db=db,
        farmer_id=farmer_id,
        plot_id=plot_id
    )

    lang = normalize_language(lang)

    get_farmer(
        db,
        farmer_id
    )

    require_farmer_plot(
        db=db,
        farmer_id=farmer_id,
        plot_id=plot_id
    )

    rows = (
        db.query(
            Alert,
            Advisory,
            Event
        )
        .join(
            Advisory,
            Advisory.id == Alert.advisory_id
        )
        .join(
            Event,
            Event.id == Advisory.event_id
        )
        .filter(
            Event.plot_id == plot_id,
            Alert.is_read == False,
            Event.status == "active"
        )
        .order_by(
            desc(
                Alert.created_at
            )
        )
        .all()
    )

    alerts = []

    for alert, advisory, event in rows:

        item = {

            "alert_id":
                alert.id,

            "advisory_id":
                advisory.id,

            "event_id":
                event.id if event else None,

            "rule_id":
                event.rule_id if event else None,

            "plot_id":
                plot_id,

            "severity":
                event.severity if event else "info",

            "title":
                getattr(
                    advisory,
                    "title",
                    None
                ),

            "message":
                advisory.message,

            "is_read":
                alert.is_read,

            "created_at":
                alert.created_at
        }

        if event is not None:
            item = enrich_farmer_item(
                db=db,
                rule_id=event.rule_id,
                item=item,
                language=lang
            )
        else:
            item["content_available"] = True
            item["summary"] = advisory.message

        alerts.append(item)

    return {

        "status":
            "success",

        "farmer_id":
            farmer_id,

        "plot_id":
            plot_id,

        "language":
            lang,

        "count":
            len(alerts),

        "alerts":
            alerts
    }


# ============================================================
# ALERT HISTORY
# ============================================================

@router.get(
    "/{farmer_id}/alerts/history"
)
def get_alert_history(
    farmer_id: int,
    plot_id: int,

    lang: str = "en",

    days: int = Query(
        30,
        ge=1,
        le=365
    ),

    severity: str = None,

    limit: int = Query(
        100,
        ge=1,
        le=500
    ),

    db: Session = Depends(get_db)
):

    lang = normalize_language(lang)

    get_farmer(
        db,
        farmer_id
    )

    require_farmer_plot(
        db=db,
        farmer_id=farmer_id,
        plot_id=plot_id
    )

    start_time = (
        datetime.now(
            timezone.utc
        )
        -
        timedelta(
            days=days
        )
    )

    query = (
        db.query(
            Alert,
            Advisory,
            Event
        )
        .join(
            Advisory,
            Advisory.id == Alert.advisory_id
        )
        .join(
            Event,
            Event.id == Advisory.event_id
        )
        .filter(
            Event.plot_id == plot_id,
            Alert.created_at >= start_time
        )
    )

    if severity:

        query = query.filter(
            Event.severity == severity
        )

    rows = (
        query
        .order_by(
            desc(
                Alert.created_at
            )
        )
        .limit(limit)
        .all()
    )

    alerts = []

    for alert, advisory, event in rows:

        item = {

            "alert_id":
                alert.id,

            "advisory_id":
                advisory.id,

            "event_id":
                event.id,

            "rule_id":
                event.rule_id,

            "plot_id":
                plot_id,

            "severity":
                event.severity,

            "title":
                getattr(
                    advisory,
                    "title",
                    None
                ),

            "message":
                advisory.message,

            "is_read":
                alert.is_read,

            "created_at":
                alert.created_at
        }

        if event is not None:
            item = enrich_farmer_item(
                db=db,
                rule_id=event.rule_id,
                item=item,
                language=lang
            )
        else:
            # Daily summaries intentionally have no Event/Rule.
            item["content_available"] = True
            item["summary"] = advisory.message

        alerts.append(item)

    return {

        "status":
            "success",

        "farmer_id":
            farmer_id,

        "plot_id":
            plot_id,

        "language":
            lang,

        "days":
            days,

        "count":
            len(alerts),

        "alerts":
            alerts
    }


# ============================================================
# NOTIFICATIONS
# ============================================================

@router.get(
    "/{farmer_id}/notifications"
)
def get_farmer_notifications(
    farmer_id: int,
    plot_id: int,

    lang: str = "en",

    limit: int = Query(
        100,
        ge=1,
        le=500
    ),

    db: Session = Depends(get_db)
):

    lang = normalize_language(lang)

    get_farmer(
        db,
        farmer_id
    )

    require_farmer_plot(
        db=db,
        farmer_id=farmer_id,
        plot_id=plot_id
    )

    rows = (
        db.query(
            Alert,
            Advisory,
            Event
        )
        .join(
            Advisory,
            Advisory.id == Alert.advisory_id
        )
        .outerjoin(
            Event,
            Event.id == Advisory.event_id
        )
        .filter(
            or_(
                Event.plot_id == plot_id,
                (
                    Advisory.event_id.is_(None)
                    & (Advisory.plot_id == plot_id)
                )
            )
        )
        .order_by(
            desc(
                Alert.created_at
            )
        )
        .limit(limit)
        .all()
    )

    notifications = []

    for alert, advisory, event in rows:

        item = {

            "alert_id":
                alert.id,

            "event_id":
                event.id if event else None,

            "rule_id":
                event.rule_id if event else None,

            "plot_id":
                plot_id,

            "severity":
                event.severity if event else "info",

            "title":
                getattr(
                    advisory,
                    "title",
                    None
                ),

            "message":
                advisory.message,

            "is_read":
                alert.is_read,

            "created_at":
                alert.created_at
        }

        if event is not None:
            item = enrich_farmer_item(
                db=db,
                rule_id=event.rule_id,
                item=item,
                language=lang
            )
        else:
            # Daily summary has no rule/event to enrich.
            item["content_available"] = True
            item["summary"] = advisory.message

        if (
            item.get("content_available")
            and item.get("summary")
        ):

            item["message"] = item[
                "summary"
            ]

        notifications.append(item)

    return {

        "status":
            "success",

        "farmer_id":
            farmer_id,

        "plot_id":
            plot_id,

        "language":
            lang,

        "count":
            len(notifications),

        "notifications":
            notifications
    }


# ============================================================
# UNREAD COUNT
# ============================================================

@router.get(
    "/{farmer_id}/notifications/unread-count"
)
def get_unread_notification_count(
    farmer_id: int,
    plot_id: int,
    db: Session = Depends(get_db)
):

    get_farmer(
        db,
        farmer_id
    )

    require_farmer_plot(
        db=db,
        farmer_id=farmer_id,
        plot_id=plot_id
    )

    count = (
        db.query(Alert)
        .join(
            Advisory,
            Advisory.id == Alert.advisory_id
        )
        .outerjoin(
            Event,
            Event.id == Advisory.event_id
        )
        .filter(
            or_(
                Event.plot_id == plot_id,
                (
                    Advisory.event_id.is_(None)
                    & (Advisory.plot_id == plot_id)
                )
            ),
            Alert.is_read == False
        )
        .count()
    )

    return {

        "status":
            "success",

        "farmer_id":
            farmer_id,

        "plot_id":
            plot_id,

        "unread_count":
            count
    }


# ============================================================
# MARK ONE NOTIFICATION READ
# ============================================================

@router.post(
    "/{farmer_id}/notifications/{alert_id}/read"
)
def mark_notification_read(
    farmer_id: int,
    alert_id: int,
    plot_id: int,
    db: Session = Depends(get_db)
):

    get_farmer(
        db,
        farmer_id
    )

    require_farmer_plot(
        db=db,
        farmer_id=farmer_id,
        plot_id=plot_id
    )

    alert = (
        db.query(Alert)
        .join(
            Advisory,
            Advisory.id == Alert.advisory_id
        )
        .join(
            Event,
            Event.id == Advisory.event_id
        )
        .filter(
            Alert.id == alert_id,
            Event.plot_id == plot_id
        )
        .first()
    )

    if not alert:

        raise HTTPException(
            status_code=404,
            detail="Notification not found for this plot"
        )

    alert.is_read = True

    db.commit()

    return {

        "status":
            "success",

        "farmer_id":
            farmer_id,

        "plot_id":
            plot_id,

        "alert_id":
            alert_id,

        "is_read":
            True
    }


# ============================================================
# MARK ALL READ
# ============================================================

@router.post(
    "/{farmer_id}/notifications/read-all"
)
def mark_all_notifications_read(
    farmer_id: int,
    plot_id: int,
    db: Session = Depends(get_db)
):

    get_farmer(
        db,
        farmer_id
    )

    require_farmer_plot(
        db=db,
        farmer_id=farmer_id,
        plot_id=plot_id
    )

    alerts = (
        db.query(Alert)
        .join(
            Advisory,
            Advisory.id == Alert.advisory_id
        )
        .join(
            Event,
            Event.id == Advisory.event_id
        )
        .filter(
            Event.plot_id == plot_id,
            Alert.is_read == False
        )
        .all()
    )

    for alert in alerts:
        alert.is_read = True

    db.commit()

    return {

        "status":
            "success",

        "farmer_id":
            farmer_id,

        "plot_id":
            plot_id,

        "marked_count":
            len(alerts)
    }
