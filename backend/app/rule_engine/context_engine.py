from datetime import date
from app.rule_engine.stage_context import (
    enrich_stage_rule_context
)
from app.models.device_assignment import (
    DeviceAssignment
)

from app.models.crop_cycle import (
    CropCycle
)

from app.models.crop import Crop

from app.models.crop_cycle_stage_status import (
    CropCycleStageStatus
)

from app.services.sensor_repository import (
    SensorRepository
)

from app.lifecycle.lifecycle_service import (
    get_crop_lifecycle
)


def build_sensor_context(
    db,
    device_id
):

    # ==================================================
    # DEVICE ASSIGNMENT
    # ==================================================

    assignment = db.query(
        DeviceAssignment
    ).filter(
        DeviceAssignment.device_id == device_id
    ).first()

    if not assignment:

        return None

    # ==================================================
    # ACTIVE CROP CYCLE
    # ==================================================

    active_cycle = db.query(
        CropCycle
    ).filter(
        CropCycle.plot_id == assignment.plot_id,
        CropCycle.status == "active"
    ).first()

    if not active_cycle:

        return None

    # ==================================================
    # CROP DETAILS
    # ==================================================

    crop = db.query(
        Crop
    ).filter(
        Crop.id == active_cycle.crop_id
    ).first()

    # ==================================================
    # STAGE STATUS
    # ==================================================

    stage_status = db.query(
        CropCycleStageStatus
    ).filter(
        CropCycleStageStatus.crop_cycle_id
        == active_cycle.id
    ).first()

    # ==================================================
    # SENSOR VALUES
    # ==================================================

    sensor_values = SensorRepository.get_latest_sensor_values(
        db=db,
        device_id=device_id
    )   

    
    # ==================================================
    # CROP LIFECYCLE
    # ==================================================

    lifecycle = get_crop_lifecycle(
        db=db,
        crop_cycle=active_cycle
    )

    current_day = lifecycle[
        "current_day"
    ]

    current_stage = lifecycle[
        "current_stage"
    ]


    # ==================================================
    # FINAL UNIFIED CONTEXT
    # ==================================================

    context = {

        "device_id": device_id,

        "farmer_id": assignment.farmer_id,

        "plot_id": assignment.plot_id,

        "crop_id": active_cycle.crop_id,

        "crop": crop.name,

        "current_stage":
            current_stage,

        "current_day": current_day
    }

    # ==================================================
    # MERGE SENSOR VALUES
    #==================================================

    context.update(
        sensor_values
    )

    context = enrich_stage_rule_context(
        context=context,
        crop_cycle=active_cycle
    )

    return context
