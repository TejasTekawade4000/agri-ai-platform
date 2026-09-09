from datetime import datetime, timedelta, timezone

from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    Query
)

from sqlalchemy.orm import Session
from sqlalchemy import desc, text

from app.db.session import get_db

from app.models.farmer import Farmer
from app.models.device_master import DeviceMaster
from app.models.device_assignment import DeviceAssignment

from app.models.irrigation_controller_telemetry import (
    IrrigationControllerTelemetry
)

from app.services.irrigation_session_service import (
    get_irrigation_summary
)



from app.schemas.irrigation import (
    IrrigationCommandRequest,
    IrrigationStateRequest
)

from app.services.irrigation_command_service import (
    execute_command
)

from app.models.irrigation_command import (
    IrrigationCommand
)

from app.models.irrigation_control_mode import (
    IrrigationControlMode
)

from app.schemas.irrigation import (
    IrrigationModeRequest
)

from app.services.plot_context_service import (
    require_farmer_plot
)

from app.models.irrigation_timer_schedule import (
    IrrigationTimerSchedule
)

from app.schemas.irrigation import (
    IrrigationTimerScheduleRequest
)

from app.schemas.irrigation import (
    IrrigationAutomationSettingsRequest
)



router = APIRouter(
    prefix="/farmers/{farmer_id}/irrigation",
    tags=["Farmer Irrigation"]
)


# ============================================================
# HELPERS
# ============================================================

def validate_farmer(
    db,
    farmer_id
):

    farmer = (
        db.query(Farmer)
        .filter(
            Farmer.id == farmer_id
        )
        .first()
    )

    if not farmer:

        raise HTTPException(
            status_code=404,
            detail="Farmer not found"
        )

    return farmer


def get_farmer_controller(
    db,
    farmer_id,
    plot_id,
    device_id
):

    require_farmer_plot(
        db=db,
        farmer_id=farmer_id,
        plot_id=plot_id
    )

    row = (
        db.query(
            DeviceMaster,
            DeviceAssignment
        )
        .join(
            DeviceAssignment,
            DeviceAssignment.device_id
            == DeviceMaster.id
        )
        .filter(
            DeviceMaster.id
            == device_id,

            DeviceMaster.device_type
            == "Irrigation Controller",

            DeviceMaster.is_active
            == True,

            DeviceAssignment.farmer_id
            == farmer_id,

            DeviceAssignment.plot_id
            == plot_id
        )
        .first()
    )

    if not row:

        raise HTTPException(
            status_code=404,
            detail=(
                "Irrigation controller not found "
                "for selected plot"
            )
        )

    return row


def serialize_telemetry(
    row
):

    return {

        "event_time":
            row.event_time,

        "device_id":
            row.device_id,

        "imei":
            row.imei,

        "sequence_no":
            row.sequence_no,

        "actuators": {

            "pump_a":
                row.pump_a,

            "dosing_a":
                row.dosing_a,

            "dosing_b":
                row.dosing_b,

            "valve_a":
                row.valve_a,

            "valve_b":
                row.valve_b,

            "valve_c":
                row.valve_c
        },

        "water": {

            "level":
                row.water_level,

            # Values currently returned exactly
            # as received from the controller.
            "ph_raw":
                row.water_ph,

            "ec_raw":
                row.water_ec
        }
    }


def ensure_controller_online(
    db,
    device_id,
    timeout_seconds=90
):

    latest = (
        db.query(
            IrrigationControllerTelemetry
        )
        .filter(
            IrrigationControllerTelemetry.device_id
            == device_id
        )
        .order_by(
            desc(
                IrrigationControllerTelemetry.event_time
            )
        )
        .first()
    )

    if latest is None:

        raise HTTPException(
            status_code=409,
            detail=(
                "Controller has no telemetry. "
                "Command rejected."
            )
        )

    now = datetime.now(
        timezone.utc
    )

    age_seconds = (
        now
        -
        latest.event_time.astimezone(
            timezone.utc
        )
    ).total_seconds()

    if age_seconds > timeout_seconds:

        raise HTTPException(
            status_code=409,
            detail=(
                "Controller is offline or stale. "
                "Command rejected."
            )
        )

    return latest


# ============================================================
# CONTROLLER LIST
# ============================================================

@router.get(
    "/controllers"
)
def list_irrigation_controllers(
    farmer_id: int,
    plot_id: int,
    db: Session = Depends(get_db)
):

    validate_farmer(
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
            DeviceMaster,
            DeviceAssignment
        )
        .join(
            DeviceAssignment,
            DeviceAssignment.device_id
            == DeviceMaster.id
        )
        .filter(
            DeviceAssignment.farmer_id
            == farmer_id,

            DeviceAssignment.plot_id
            == plot_id,

            DeviceMaster.device_type
            == "Irrigation Controller",

            DeviceMaster.is_active
            == True
        )
        .order_by(
            DeviceMaster.id
        )
        .all()
    )

    controllers = []

    for device, assignment in rows:

        latest = (
            db.query(
                IrrigationControllerTelemetry
            )
            .filter(
                IrrigationControllerTelemetry.device_id
                == device.id
            )
            .order_by(
                desc(
                    IrrigationControllerTelemetry.event_time
                )
            )
            .first()
        )

        controllers.append({

            "device_id":
                device.id,

            "imei":
                device.imei,

            "serial_number":
                device.serial_number,

            "device_type":
                device.device_type,

            "farm_id":
                assignment.farm_id,

            "plot_id":
                assignment.plot_id,

            "is_active":
                device.is_active,

            "last_seen":
                (
                    latest.event_time
                    if latest
                    else None
                )
        })

    return {

        "status":
            "success",

        "farmer_id":
            farmer_id,

        "plot_id":
            plot_id,

        "count":
            len(controllers),

        "controllers":
            controllers
    }


# ============================================================
# LATEST CONTROLLER STATUS
# ============================================================

@router.get(
    "/controllers/{device_id}/latest"
)
def get_controller_latest(
    farmer_id: int,
    device_id: int,
    plot_id: int,
    db: Session = Depends(get_db)
):

    validate_farmer(
        db,
        farmer_id
    )

    get_farmer_controller(
        db,
        farmer_id,
        plot_id,
        device_id
    )

    latest = (
        db.query(
            IrrigationControllerTelemetry
        )
        .filter(
            IrrigationControllerTelemetry.device_id
            == device_id
        )
        .order_by(
            desc(
                IrrigationControllerTelemetry.event_time
            )
        )
        .first()
    )

    if not latest:

        raise HTTPException(
            status_code=404,
            detail="No controller telemetry available"
        )

    # Controller currently sends approximately
    # every 18 seconds.
    #
    # Consider device online if data received
    # within the last 90 seconds.

    now = datetime.now(
        timezone.utc
    )

    age_seconds = (
        now
        -
        latest.event_time.astimezone(
            timezone.utc
        )
    ).total_seconds()

    online = (
        age_seconds <= 90
    )

    # ============================================================
    # IRRIGATION SESSION SUMMARY
    # ============================================================

    irrigation_summary = (
        get_irrigation_summary(
            db=db,
            device_id=device_id
        )
    )

    # ============================================================
    # FINAL RESPONSE
    # ============================================================

    return {

        "status":
            "success",

        "farmer_id":
            farmer_id,


        "plot_id":
            plot_id,

        "online":
            online,

        "last_seen_seconds_ago":
            round(
                max(age_seconds, 0),
                2
            ),

        "controller": {

            "device_id":
                latest.device_id,

            "imei":
                latest.imei,

            "sequence_no":
                latest.sequence_no,

            "event_time":
                latest.event_time,

            "irrigation":
                irrigation_summary,

            "water": {

                "level":
                    latest.water_level,

                "ph_raw":
                    latest.water_ph,

                "ec_raw":
                    latest.water_ec
            },

            "soil": {

                "moisture":
                    latest.soil_moisture,

                "temperature":
                    latest.soil_temperature,

                "ec":
                    latest.soil_ec,

                "ph":
                    latest.soil_ph
            }
        }
    }


# ============================================================
# SEND IRRIGATION COMMAND
# ============================================================

@router.post(
    "/controllers/{device_id}/commands",
    include_in_schema=False
)
def send_irrigation_command(
    farmer_id: int,
    device_id: int,
    plot_id: int,
    request: IrrigationCommandRequest,
    db: Session = Depends(get_db)
):

    validate_farmer(
        db,
        farmer_id
    )

    # ========================================================
    # VERIFY OWNERSHIP
    # ========================================================

    controller_row = (
        get_farmer_controller(
            db,
            farmer_id,
            plot_id,
            device_id
        )
    )

    # get_farmer_controller() returns:
    # (DeviceMaster, DeviceAssignment)

    device = controller_row[0]

    assignment = controller_row[1]

    # ========================================================
    # MANUAL MODE OWNERSHIP GATE
    # ========================================================
    # Generic/manual actuator commands are allowed ONLY
    # when the controller is in MANUAL mode.
    #
    # AUTO mode belongs to soil-moisture automation.
    # TIMER mode belongs to the irrigation scheduler.
    # ========================================================

    require_irrigation_mode(
        db=db,
        device_id=device.id,
        required_mode="manual"
    )

    # ========================================================
    # VERIFY CONTROLLER ONLINE
    # ========================================================

    latest = ensure_controller_online(
        db=db,
        device_id=device_id
    )

    # ========================================================
    # NO-OP CHECK
    # ========================================================

    actuator_map = {

        "Pump_A":
            "pump_a",

        "Dosing_A":
            "dosing_a",

        "Dosing_B":
            "dosing_b",

        "Valve_A":
            "valve_a",

        "Valve_B":
            "valve_b",

        "Valve_C":
            "valve_c"
    }

    current_state = getattr(
        latest,
        actuator_map[
            request.actuator
        ],
        None
    )

    if (
        current_state
        ==
        request.state
    ):

        return {

            "status":
                "success",

            "result":
                "already_in_requested_state",

            "farmer_id":
                farmer_id,

            "device_id":
                device_id,

            "actuator":
                request.actuator,

            "state":
                request.state,

            "message":
                (
                    f"{request.actuator} is "
                    f"already in requested state."
                )
        }

    # ========================================================
    # EXECUTE COMMAND
    # ========================================================

    try:

        command = execute_command(

            db=db,

            farmer_id=
                farmer_id,

            farm_id=
                assignment.farm_id,

            plot_id=
                assignment.plot_id,

            device_id=
                device.id,

            imei=
                device.imei,

            actuator=
                request.actuator,

            state=
                request.state
        )

    except ValueError as exc:

        raise HTTPException(
            status_code=400,
            detail=str(exc)
        )

    except Exception as exc:

        raise HTTPException(
            status_code=500,
            detail=(
                "Command publish failed: "
                + str(exc)
            )
        )

    return {

        "status":
            "success",

        "result":
            "command_published",

        "message":
            (
                "Command published. "
                "Waiting for controller confirmation."
            ),

        "command": {

            "id":
                command.id,

            "command_uuid":
                command.command_uuid,

            "farmer_id":
                farmer_id,

            "device_id":
                command.device_id,

            "imei":
                command.imei,

            "actuator":
                command.actuator,

            "previous_state":
                command.previous_state,

            "requested_state":
                command.requested_state,

            "command_status":
                command.status,

            "requested_at":
                command.requested_at,

            "published_at":
                command.published_at
        }
    }


# ============================================================
# GET COMMAND STATUS
# ============================================================

@router.get(
    "/commands/{command_uuid}"
)
def get_irrigation_command_status(
    farmer_id: int,
    command_uuid: str,
    plot_id: int,
    db: Session = Depends(get_db)
):

    command = (
        db.query(
            IrrigationCommand
        )
        .filter(
            IrrigationCommand.command_uuid
            == command_uuid,

            IrrigationCommand.farmer_id
            == farmer_id,

            IrrigationCommand.plot_id
            == plot_id
        )
        .first()
    )

    if command is None:

        raise HTTPException(
            status_code=404,
            detail="Command not found"
        )

    return {

        "status":
            "success",

        "command": {

            "id":
                command.id,

            "command_uuid":
                command.command_uuid,

            "device_id":
                command.device_id,

            "imei":
                command.imei,

            "actuator":
                command.actuator,

            "previous_state":
                command.previous_state,

            "requested_state":
                command.requested_state,

            "command_status":
                command.status,

            "requested_at":
                command.requested_at,

            "published_at":
                command.published_at,

            "confirmed_at":
                command.confirmed_at,

            "failed_at":
                command.failed_at,

            "failure_reason":
                command.failure_reason
        }
    }


# ============================================================
# DEDICATED ACTUATOR COMMAND HELPER
# ============================================================

def require_irrigation_mode(
    db,
    device_id,
    required_mode
):
    """
    Ensure that the irrigation controller is currently
    owned by the requested control mode.
    """

    mode_row = (
        db.query(IrrigationControlMode)
        .filter(
            IrrigationControlMode.device_id
            == device_id
        )
        .first()
    )

    current_mode = (
        mode_row.mode
        if mode_row
        else "manual"
    )

    current_mode = str(
        current_mode
    ).strip().lower()

    if current_mode != required_mode:

        raise HTTPException(
            status_code=409,
            detail={
                "error":
                    "irrigation_mode_conflict",

                "message":
                    (
                        f"Irrigation controller is in "
                        f"{current_mode.upper()} mode. "
                        f"Switch to {required_mode.upper()} "
                        f"mode to perform this operation."
                    ),

                "current_mode":
                    current_mode,

                "required_mode":
                    required_mode,

                "device_id":
                    device_id
            }
        )

    return current_mode


def execute_actuator_api_command(
    db,
    farmer_id,
    plot_id,
    device_id,
    actuator,
    requested_state,
    force=False
):

    # ========================================================
    # FARMER VALIDATION
    # ========================================================

    validate_farmer(
        db,
        farmer_id
    )

    # ========================================================
    # CONTROLLER OWNERSHIP VALIDATION
    # ========================================================

    controller_row = (
        get_farmer_controller(
            db,
            farmer_id,
            plot_id,
            device_id
        )
    )

    device = controller_row[0]
    assignment = controller_row[1]

    # ========================================================
    # MANUAL MODE OWNERSHIP GATE
    # ========================================================
    # Dashboard/manual actuator commands are allowed ONLY
    # when the farmer has selected MANUAL irrigation mode.
    #
    # AUTO mode is owned by the soil-moisture automation.
    # TIMER mode is owned by the irrigation scheduler.
    # ========================================================

    require_irrigation_mode(
        db=db,
        device_id=device.id,
        required_mode="manual"
    )

    # ========================================================
    # CONTROLLER ONLINE CHECK
    # ========================================================

    latest = ensure_controller_online(
        db=db,
        device_id=device_id
    )

    # ========================================================
    # MAP HARDWARE REGISTER -> TELEMETRY COLUMN
    # ========================================================

    actuator_map = {

        "Pump_A":
            "pump_a",

        "Dosing_A":
            "dosing_a",

        "Dosing_B":
            "dosing_b",

        "Valve_A":
            "valve_a",

        "Valve_B":
            "valve_b"
    }

    telemetry_column = (
        actuator_map[
            actuator
        ]
    )

    current_state = getattr(
        latest,
        telemetry_column,
        None
    )

    # ========================================================
    # NO-OP PROTECTION
    # ========================================================

    if (
        current_state == requested_state
        and requested_state == 1
        and not force
    ):

        return {

            "status":
                "success",

            "result":
                "already_in_requested_state",

            "farmer_id":
                farmer_id,

            "device_id":
                device_id,

            "actuator":
                actuator,

            "current_state":
                current_state,

            "requested_state":
                requested_state,

            "message":
                (
                    f"{actuator} is already "
                    f"in requested state."
                )
        }

    # ========================================================
    # EXECUTE MQTT COMMAND
    # ========================================================

    try:

        command = execute_command(

            db=db,

            farmer_id=
                farmer_id,

            farm_id=
                assignment.farm_id,

            plot_id=
                assignment.plot_id,

            device_id=
                device.id,

            imei=
                device.imei,

            actuator=
                actuator,

            state=
                requested_state
        )

    except ValueError as exc:

        raise HTTPException(
            status_code=400,
            detail=str(exc)
        )

    except Exception as exc:

        raise HTTPException(
            status_code=500,
            detail=(
                "Command publish failed: "
                + str(exc)
            )
        )

    # ========================================================
    # RESPONSE
    # ========================================================

    return {

        "status":
            "success",

        "result":
            "command_published",

        "message":
            (
                "Command published. "
                "Waiting for controller confirmation."
            ),

        "command": {

            "id":
                command.id,

            "command_uuid":
                command.command_uuid,

            "device_id":
                command.device_id,

            "imei":
                command.imei,

            "actuator":
                command.actuator,

            "previous_state":
                command.previous_state,

            "requested_state":
                command.requested_state,

            "command_status":
                command.status,

            "requested_at":
                command.requested_at,

            "published_at":
                command.published_at
        }
    }


# ============================================================
# MAIN IRRIGATION PUMP
# ============================================================

@router.post(
    "/controllers/{device_id}/pump",
)
def control_main_pump(
    farmer_id: int,
    device_id: int,
    plot_id: int,
    request: IrrigationStateRequest,
    db: Session = Depends(get_db)
):

    return execute_actuator_api_command(
        db=db,
        farmer_id=farmer_id,
        plot_id=plot_id,
        device_id=device_id,
        actuator="Pump_A",
        requested_state=request.state,
        force=request.force
    )


# ============================================================
# VALVE A
# ============================================================

@router.post(
    "/controllers/{device_id}/valve-a",
)
def control_valve_a(
    farmer_id: int,
    device_id: int,
    plot_id: int,
    request: IrrigationStateRequest,
    db: Session = Depends(get_db)
):

    return execute_actuator_api_command(
        db=db,
        farmer_id=farmer_id,
        plot_id=plot_id,
        device_id=device_id,
        actuator="Valve_A",
        requested_state=request.state,
        force=request.force
    )


# ============================================================
# VALVE B
# ============================================================

@router.post(
    "/controllers/{device_id}/valve-b",
)
def control_valve_b(
    farmer_id: int,
    device_id: int,
    plot_id: int,
    request: IrrigationStateRequest,
    db: Session = Depends(get_db)
):

    return execute_actuator_api_command(
        db=db,
        farmer_id=farmer_id,
        plot_id=plot_id,
        device_id=device_id,
        actuator="Valve_B",
        requested_state=request.state,
        force=request.force
    )


# ============================================================
# DOSING PUMP A
# ============================================================

@router.post(
    "/controllers/{device_id}/dosing-a",
)
def control_dosing_a(
    farmer_id: int,
    device_id: int,
    plot_id: int,
    request: IrrigationStateRequest,
    db: Session = Depends(get_db)
):

    return execute_actuator_api_command(
        db=db,
        farmer_id=farmer_id,
        plot_id=plot_id,
        device_id=device_id,
        actuator="Dosing_A",
        requested_state=request.state,
        force=request.force
    )


# ============================================================
# DOSING PUMP B
# ============================================================

@router.post(
    "/controllers/{device_id}/dosing-b",
)
def control_dosing_b(
    farmer_id: int,
    device_id: int,
    plot_id: int,
    request: IrrigationStateRequest,
    db: Session = Depends(get_db)
):

    return execute_actuator_api_command(
        db=db,
        farmer_id=farmer_id,
        plot_id=plot_id,
        device_id=device_id,
        actuator="Dosing_B",
        requested_state=request.state,
        force=request.force
    )


# ============================================================
# IRRIGATION CONTROL MODE
# ============================================================

@router.get(
    "/controllers/{device_id}/mode"
)
def get_irrigation_mode(
    farmer_id: int,
    device_id: int,
    plot_id: int,
    db: Session = Depends(get_db)
):

    controller_row = get_farmer_controller(
        db=db,
        farmer_id=farmer_id,
        plot_id=plot_id,
        device_id=device_id
    )

    device = controller_row[0]

    mode_row = (
        db.query(IrrigationControlMode)
        .filter(
            IrrigationControlMode.device_id
            == device.id,

            IrrigationControlMode.farmer_id
            == farmer_id,

            IrrigationControlMode.plot_id
            == plot_id
        )
        .first()
    )

    mode = (
        mode_row.mode
        if mode_row
        else "manual"
    )

    return {
        "status": "success",
        "farmer_id": farmer_id,
        "plot_id": plot_id,
        "device_id": device.id,
        "imei": device.imei,
        "mode": mode
    }


@router.put(
    "/controllers/{device_id}/mode"
)
def set_irrigation_mode(
    request: IrrigationModeRequest,
    farmer_id: int,
    device_id: int,
    plot_id: int,
    db: Session = Depends(get_db)
):

    controller_row = get_farmer_controller(
        db=db,
        farmer_id=farmer_id,
        plot_id=plot_id,
        device_id=device_id
    )

    device = controller_row[0]
    assignment = controller_row[1]

    mode_row = (
        db.query(IrrigationControlMode)
        .filter(
            IrrigationControlMode.device_id
            == device.id
        )
        .first()
    )

    previous_mode = (
        mode_row.mode
        if mode_row
        else "manual"
    )

    if mode_row is None:

        mode_row = IrrigationControlMode(
            device_id=device.id,
            farmer_id=farmer_id,
            farm_id=assignment.farm_id,
            plot_id=plot_id,
            mode=request.mode
        )

        db.add(mode_row)

    else:

        mode_row.farmer_id = farmer_id
        mode_row.farm_id = assignment.farm_id
        mode_row.plot_id = plot_id
        mode_row.mode = request.mode
        mode_row.updated_at = datetime.now(
            timezone.utc
        )

    db.commit()
    db.refresh(mode_row)

    return {
        "status": "success",
        "message": "Irrigation mode updated",
        "farmer_id": farmer_id,
        "plot_id": plot_id,
        "device_id": device.id,
        "imei": device.imei,
        "previous_mode": previous_mode,
        "mode": mode_row.mode,
        "updated_at": mode_row.updated_at
    }


# ============================================================
# IRRIGATION TIMER SCHEDULE
# ============================================================

@router.get(
    "/controllers/{device_id}/timer"
)
def get_irrigation_timer_schedule(
    farmer_id: int,
    device_id: int,
    plot_id: int,
    db: Session = Depends(get_db)
):

    controller_row = get_farmer_controller(
        db=db,
        farmer_id=farmer_id,
        plot_id=plot_id,
        device_id=device_id
    )

    device = controller_row[0]

    schedule = (
        db.query(IrrigationTimerSchedule)
        .filter(
            IrrigationTimerSchedule.device_id
            == device.id,

            IrrigationTimerSchedule.farmer_id
            == farmer_id,

            IrrigationTimerSchedule.plot_id
            == plot_id
        )
        .first()
    )

    if not schedule:

        return {
            "status": "success",
            "configured": False,
            "farmer_id": farmer_id,
            "plot_id": plot_id,
            "device_id": device_id,
            "schedule": None
        }

    days = []

    if schedule.days_of_week:

        days = [
            int(x)
            for x in schedule.days_of_week.split(",")
            if x.strip() != ""
        ]

    return {

        "status": "success",

        "configured": True,

        "farmer_id": farmer_id,

        "plot_id": plot_id,

        "device_id": device_id,

        "imei": device.imei,

        "schedule": {

            "id":
                schedule.id,

            "start_time":
                schedule.start_time.strftime(
                    "%H:%M"
                ),

            "duration_minutes":
                schedule.duration_minutes,

            "days_of_week":
                days,

            "enabled":
                schedule.enabled,

            "last_started_on":
                schedule.last_started_on,

            "active_until":
                schedule.active_until,

            "updated_at":
                schedule.updated_at
        }
    }


@router.put(
    "/controllers/{device_id}/timer"
)
def update_irrigation_timer_schedule(
    farmer_id: int,
    device_id: int,
    plot_id: int,
    request: IrrigationTimerScheduleRequest,
    db: Session = Depends(get_db)
):

    from datetime import datetime

    controller_row = get_farmer_controller(
        db=db,
        farmer_id=farmer_id,
        plot_id=plot_id,
        device_id=device_id
    )

    device = controller_row[0]
    assignment = controller_row[1]

    # --------------------------------------------------------
    # Validate time
    # --------------------------------------------------------

    try:

        parsed_time = datetime.strptime(
            request.start_time,
            "%H:%M"
        ).time()

    except ValueError:

        raise HTTPException(
            status_code=400,
            detail=(
                "start_time must use HH:MM "
                "24-hour format."
            )
        )

    # --------------------------------------------------------
    # Validate duration
    # --------------------------------------------------------

    if (
        request.duration_minutes < 1
        or request.duration_minutes > 1440
    ):

        raise HTTPException(
            status_code=400,
            detail=(
                "duration_minutes must be "
                "between 1 and 1440."
            )
        )

    # --------------------------------------------------------
    # Validate weekdays
    # Monday=0 ... Sunday=6
    # --------------------------------------------------------

    days = sorted(
        set(
            request.days_of_week
        )
    )

    if not days:

        raise HTTPException(
            status_code=400,
            detail="Select at least one day."
        )

    for day in days:

        if day < 0 or day > 6:

            raise HTTPException(
                status_code=400,
                detail=(
                    "days_of_week values must "
                    "be between 0 and 6."
                )
            )

    days_string = ",".join(
        str(x)
        for x in days
    )

    schedule = (
        db.query(IrrigationTimerSchedule)
        .filter(
            IrrigationTimerSchedule.device_id
            == device.id
        )
        .first()
    )

    if not schedule:

        schedule = IrrigationTimerSchedule(

            device_id=
                device.id,

            farmer_id=
                farmer_id,

            farm_id=
                assignment.farm_id,

            plot_id=
                plot_id,

            imei=
                device.imei,

            start_time=
                parsed_time,

            duration_minutes=
                request.duration_minutes,

            days_of_week=
                days_string,

            enabled=
                request.enabled
        )

        db.add(
            schedule
        )

    else:

        schedule.farmer_id = (
            farmer_id
        )

        schedule.farm_id = (
            assignment.farm_id
        )

        schedule.plot_id = (
            plot_id
        )

        schedule.imei = (
            device.imei
        )

        schedule.start_time = (
            parsed_time
        )

        schedule.duration_minutes = (
            request.duration_minutes
        )

        schedule.days_of_week = (
            days_string
        )

        schedule.enabled = (
            request.enabled
        )

        # Schedule changed:
        # allow it to run again using new configuration.
        schedule.last_started_on = None

        schedule.updated_at = (
            datetime.now().astimezone()
        )

    db.commit()

    db.refresh(
        schedule
    )

    return {

        "status":
            "success",

        "message":
            "Irrigation timer schedule saved",

        "farmer_id":
            farmer_id,

        "plot_id":
            plot_id,

        "device_id":
            device_id,

        "imei":
            device.imei,

        "schedule": {

            "id":
                schedule.id,

            "start_time":
                schedule.start_time.strftime(
                    "%H:%M"
                ),

            "duration_minutes":
                schedule.duration_minutes,

            "days_of_week":
                days,

            "enabled":
                schedule.enabled
        }
    }


@router.delete(
    "/controllers/{device_id}/timer"
)
def delete_irrigation_timer_schedule(
    farmer_id: int,
    device_id: int,
    plot_id: int,
    db: Session = Depends(get_db)
):

    controller_row = get_farmer_controller(
        db=db,
        farmer_id=farmer_id,
        plot_id=plot_id,
        device_id=device_id
    )

    device = controller_row[0]

    schedule = (
        db.query(IrrigationTimerSchedule)
        .filter(
            IrrigationTimerSchedule.device_id
            == device.id,

            IrrigationTimerSchedule.farmer_id
            == farmer_id,

            IrrigationTimerSchedule.plot_id
            == plot_id
        )
        .first()
    )

    if not schedule:

        return {
            "status": "success",
            "message": "No timer schedule configured"
        }

    db.delete(
        schedule
    )

    db.commit()

    return {

        "status":
            "success",

        "message":
            "Irrigation timer schedule deleted",

        "device_id":
            device_id
    }


# ============================================================
# AUTO IRRIGATION AUTOMATION SETTINGS
# ============================================================

@router.get(
    "/controllers/{device_id}/automation-settings"
)
def get_irrigation_automation_settings(
    farmer_id: int,
    device_id: int,
    plot_id: int,
    db: Session = Depends(get_db)
):

    validate_farmer(
        db,
        farmer_id
    )

    get_farmer_controller(
        db,
        farmer_id,
        plot_id,
        device_id
    )

    row = db.execute(
        text(
            """
            SELECT
                min_moisture,
                max_moisture,
                telemetry_interval_seconds,
                updated_at
            FROM irrigation_automation_settings
            WHERE device_id = :device_id
              AND farmer_id = :farmer_id
              AND plot_id = :plot_id
            LIMIT 1
            """
        ),
        {
            "device_id": device_id,
            "farmer_id": farmer_id,
            "plot_id": plot_id
        }
    ).mappings().first()

    if row is None:

        raise HTTPException(
            status_code=404,
            detail="Irrigation automation settings not found"
        )

    return {
        "status": "success",
        "farmer_id": farmer_id,
        "plot_id": plot_id,
        "device_id": device_id,

        "min_moisture":
            float(row["min_moisture"]),

        "max_moisture":
            float(row["max_moisture"]),

        "telemetry_interval_seconds":
            row["telemetry_interval_seconds"],

        "updated_at":
            row["updated_at"]
    }


@router.put(
    "/controllers/{device_id}/automation-settings"
)
def update_irrigation_automation_settings(
    farmer_id: int,
    device_id: int,
    plot_id: int,
    request: IrrigationAutomationSettingsRequest,
    db: Session = Depends(get_db)
):

    validate_farmer(
        db,
        farmer_id
    )

    controller_row = get_farmer_controller(
        db,
        farmer_id,
        plot_id,
        device_id
    )

    device = controller_row[0]
    assignment = controller_row[1]

    minimum = float(
        request.min_moisture
    )

    maximum = float(
        request.max_moisture
    )

    if minimum < 0 or minimum > 100:

        raise HTTPException(
            status_code=422,
            detail="min_moisture must be between 0 and 100"
        )

    if maximum < 0 or maximum > 100:

        raise HTTPException(
            status_code=422,
            detail="max_moisture must be between 0 and 100"
        )

    if minimum >= maximum:

        raise HTTPException(
            status_code=422,
            detail=(
                "min_moisture must be less than "
                "max_moisture"
            )
        )

    db.execute(
        text(
            """
            INSERT INTO irrigation_automation_settings
            (
                device_id,
                farmer_id,
                farm_id,
                plot_id,
                min_moisture,
                max_moisture,
                telemetry_interval_seconds,
                created_at,
                updated_at
            )
            VALUES
            (
                :device_id,
                :farmer_id,
                :farm_id,
                :plot_id,
                :min_moisture,
                :max_moisture,
                2,
                NOW(),
                NOW()
            )

            ON CONFLICT (device_id)

            DO UPDATE SET
                farmer_id = EXCLUDED.farmer_id,
                farm_id = EXCLUDED.farm_id,
                plot_id = EXCLUDED.plot_id,
                min_moisture = EXCLUDED.min_moisture,
                max_moisture = EXCLUDED.max_moisture,
                updated_at = NOW()
            """
        ),
        {
            "device_id":
                device_id,

            "farmer_id":
                farmer_id,

            "farm_id":
                assignment.farm_id,

            "plot_id":
                plot_id,

            "min_moisture":
                minimum,

            "max_moisture":
                maximum
        }
    )

    db.commit()

    return {
        "status": "success",
        "message":
            "AUTO irrigation thresholds updated",

        "device_id":
            device_id,

        "imei":
            device.imei,

        "plot_id":
            plot_id,

        "min_moisture":
            minimum,

        "max_moisture":
            maximum
    }
