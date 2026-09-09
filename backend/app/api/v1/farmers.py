from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.db.session import get_db

from sqlalchemy import desc

from app.models.advisory import Advisory
from app.models.event import Event
from app.models.rule import Rule
from app.services.advisory_content_service import enrich_farmer_item, normalize_language
from app.models.farmer import Farmer
from app.models.farm import Farm
from app.models.plot import Plot
from app.models.crop_cycle import CropCycle
from app.models.crop import Crop
from app.models.crop_cycle_stage_status import CropCycleStageStatus
from app.models.device_assignment import DeviceAssignment
from app.models.device_master import DeviceMaster

from app.lifecycle.lifecycle_service import (
    get_crop_lifecycle
)

from app.services.plot_context_service import (
    require_farmer_plot
)

from app.services.localization_service import (
    stage_display_name,
    status_display_name,
    device_type_display_name
)


router = APIRouter(
    prefix="/farmers",
    tags=["Farmers"]
)


@router.get("/{farmer_id}/dashboard")
def get_farmer_dashboard(
    farmer_id: int,
    plot_id: int,
    lang: str = "en",
    db: Session = Depends(get_db)
):

    lang = normalize_language(lang)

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

    plot = require_farmer_plot(
        db=db,
        farmer_id=farmer_id,
        plot_id=plot_id
    )

    farm = (
        db.query(Farm)
        .filter(Farm.id == plot.farm_id)
        .first()
    )

    cycle = (
        db.query(CropCycle)
        .filter(
            CropCycle.plot_id == plot_id,
            CropCycle.status == "active"
        )
        .order_by(CropCycle.id.desc())
        .first()
    )

    crop_data = None

    if cycle:

        crop = (
            db.query(Crop)
            .filter(Crop.id == cycle.crop_id)
            .first()
        )

        stage = (
            db.query(CropCycleStageStatus)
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

        crop_data = {
            "id": cycle.id,

            "crop": (
                crop.name
                if crop
                else None
            ),

            "sowing_date": (
                str(cycle.sowing_date)
                if cycle.sowing_date
                else None
            ),

            "expected_harvest_date": (
                str(cycle.expected_harvest_date)
                if cycle.expected_harvest_date
                else None
            ),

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

            "current_day": (
                stage.current_day
                if stage
                else None
            )
        }

    assignments = (
        db.query(DeviceAssignment)
        .filter(
            DeviceAssignment.farmer_id == farmer_id,
            DeviceAssignment.plot_id == plot_id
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

            "device_type":
                device.device_type,

            "device_type_display":
                device_type_display_name(
                    device.device_type,
                    lang
                ),

            "imei":
                device.imei,

            "serial_number":
                device.serial_number,

            "firmware_version":
                device.firmware_version,

            "is_active":
                device.is_active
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

        "farmer": {
            "id": farmer.id,
            "name": farmer.name,
            "phone": farmer.phone
        },

        "farm": {
            "id": farm.id,
            "name": farm.farm_name,
            "village": farm.village,
            "district": farm.district,
            "state": farm.state
        } if farm else None,

        "plot": {
            "id":
                plot.id,

            "name":
                plot.plot_name,

            "area_acres":
                plot.area_acres,

            "soil_type":
                plot.soil_type,

            "irrigation_type":
                plot.irrigation_type,

            "crop_cycle":
                crop_data,

            "device_count":
                len(devices),

            "devices":
                devices
        }
    }


# ============================================================
# FARMER ADVISORIES
# ============================================================

@router.get(
    "/{farmer_id}/advisories"
)
def get_farmer_advisories(
    farmer_id: int,
    plot_id: int | None = None,
    lang: str = "en",
    limit: int = Query(
        100,
        ge=1,
        le=500
    ),
    db: Session = Depends(get_db)
):

    lang = normalize_language(lang)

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

    if plot_id is None:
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

        plot_id = assignment.plot_id

    require_farmer_plot(
        db=db,
        farmer_id=farmer_id,
        plot_id=plot_id
    )

    rows = (
        db.query(
            Advisory,
            Event,
            Rule
        )
        .join(
            Event,
            Event.id == Advisory.event_id
        )
        .join(
            Rule,
            Rule.id == Event.rule_id
        )
        .filter(
            Event.plot_id == plot_id
        )
        .order_by(
            Advisory.created_at.desc()
        )
        .limit(limit)
        .all()
    )

    result = []

    for advisory, event, rule in rows:

        item = {
            "advisory_id":
                advisory.id,

            "event_id":
                event.id,

            "plot_id":
                event.plot_id,

            "rule_id":
                event.rule_id,

            "rule_code":
                rule.rule_code,

            "rule_name":
                rule.name,

            "advisory_type":
                advisory.advisory_type,

            "original_title":
                advisory.title,

            "original_message":
                advisory.message,

            "title":
                advisory.title,

            "message":
                advisory.message,

            "severity":
                event.severity,

            "status":
                advisory.status,

            "created_at":
                advisory.created_at
        }

        item = enrich_farmer_item(
            db=db,
            rule_id=event.rule_id,
            item=item,
            language=lang
        )

        if (
            item.get("content_available")
            and item.get("summary")
        ):
            item["message"] = item["summary"]

        result.append(item)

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

        "advisories":
            result
    }
