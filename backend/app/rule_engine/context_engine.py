from app.models.device_assignment import DeviceAssignment
from app.models.crop_cycle import CropCycle
from app.models.crop import Crop
from app.models.crop_cycle_stage_status import CropCycleStageStatus


def build_sensor_context(db, device_id):

    assignment = db.query(DeviceAssignment).filter(
        DeviceAssignment.device_id == device_id
    ).first()

    if not assignment:

        return None

    active_cycle = db.query(CropCycle).filter(
        CropCycle.plot_id == assignment.plot_id,
        CropCycle.status == "active"
    ).first()

    if not active_cycle:

        return None

    crop = db.query(Crop).filter(
        Crop.id == active_cycle.crop_id
    ).first()

    stage_status = db.query(CropCycleStageStatus).filter(
        CropCycleStageStatus.crop_cycle_id == active_cycle.id
    ).first()

    context = {
        "device_id": device_id,
        "plot_id": assignment.plot_id,
        "crop": crop.name,
        "current_stage": stage_status.current_stage,
        "current_day": stage_status.current_day
    }

    return context