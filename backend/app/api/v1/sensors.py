from datetime import (
    datetime,
    timedelta,
    timezone
)

from fastapi import (
    APIRouter,
    Depends,
    HTTPException
)

from sqlalchemy.orm import Session
from sqlalchemy import desc

from app.db.session import get_db

from app.models.farmer import Farmer
from app.models.device_assignment import DeviceAssignment
from app.models.device_master import DeviceMaster
from app.models.iot_sensor_data import IoTSensorData

from app.services.plot_context_service import (
    require_farmer_plot
)

from app.services.localization_service import (
    normalize_language,
    sensor_display_name,
    device_type_display_name
)


router = APIRouter(
    prefix="/farmers",
    tags=["Farmer Sensors"]
)


# ============================================================
# HELPER
# ============================================================

def get_farmer_devices(
    db: Session,
    farmer_id: int,
    plot_id: int
):

    # --------------------------------------------------------
    # Farmer validation
    # --------------------------------------------------------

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

    # --------------------------------------------------------
    # Farmer -> Plot validation
    # --------------------------------------------------------

    require_farmer_plot(
        db=db,
        farmer_id=farmer_id,
        plot_id=plot_id
    )

    # --------------------------------------------------------
    # Only devices assigned to selected plot
    # --------------------------------------------------------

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

            "is_active":
                device.is_active,

            "farm_id":
                assignment.farm_id,

            "plot_id":
                assignment.plot_id

        })

    return devices


# ============================================================
# LATEST SENSOR DATA
# ============================================================

@router.get(
    "/{farmer_id}/sensors/latest"
)
def get_latest_sensors(

    farmer_id: int,

    plot_id: int,

    lang: str = "en",

    db: Session = Depends(get_db)

):

    lang = normalize_language(
        lang
    )

    devices = get_farmer_devices(
        db=db,
        farmer_id=farmer_id,
        plot_id=plot_id
    )

    # --------------------------------------------------------
    # Valid plot but no devices assigned
    # --------------------------------------------------------

    if not devices:

        return {

            "status":
                "success",

            "farmer_id":
                farmer_id,

            "plot_id":
                plot_id,

            "language":
                lang,

            "device_count":
                0,

            "devices":
                []

        }

    response_devices = []

    # --------------------------------------------------------
    # Read data only from devices belonging to selected plot
    # --------------------------------------------------------

    for device in devices:

        imei = device["imei"]

        if not imei:
            continue

        # ====================================================
        # OPTIMIZED LATEST-PER-SENSOR QUERY
        # PostgreSQL returns only one newest row per sensor.
        # ====================================================

        rows = (
            db.query(
                IoTSensorData.sensor,
                IoTSensorData.value,
                IoTSensorData.time
            )
            .filter(
                IoTSensorData.imei == imei
            )
            .distinct(
                IoTSensorData.sensor
            )
            .order_by(
                IoTSensorData.sensor,
                IoTSensorData.time.desc()
            )
            .all()
        )

        latest = {}
        latest_timestamp = None

        for row in rows:

            latest[row.sensor] = {
                "value": row.value,
                "time": row.time
            }

            if (
                latest_timestamp is None
                or row.time > latest_timestamp
            ):
                latest_timestamp = row.time

        # ----------------------------------------------------
        # Frontend-friendly sensor dictionary
        # Internal key stays unchanged.
        # Display name changes with language.
        # ----------------------------------------------------

        sensors = {}

        for sensor, data in latest.items():

            sensors[
                sensor
            ] = {

                "display_name":
                    sensor_display_name(
                        sensor,
                        lang
                    ),

                "value":
                    data["value"],

                "time":
                    data["time"]

            }

        response_devices.append({

            "device_id":
                device[
                    "device_id"
                ],

            "device_type":
                device[
                    "device_type"
                ],

            "device_type_display":
                device_type_display_name(
                    device[
                        "device_type"
                    ],
                    lang
                ),

            "imei":
                imei,

            "serial_number":
                device[
                    "serial_number"
                ],

            "farm_id":
                device[
                    "farm_id"
                ],

            "plot_id":
                device[
                    "plot_id"
                ],

            "latest_timestamp":
                latest_timestamp,

            "sensors":
                sensors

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

        "device_count":
            len(
                response_devices
            ),

        "devices":
            response_devices

    }


# ============================================================
# SENSOR HISTORY
# ============================================================

@router.get(
    "/{farmer_id}/sensors/history"
)
def get_sensor_history(

    farmer_id: int,

    plot_id: int,

    hours: int = 24,

    lang: str = "en",

    db: Session = Depends(get_db)

):

    lang = normalize_language(
        lang
    )

    if hours < 1:

        raise HTTPException(
            status_code=400,
            detail="hours must be greater than 0"
        )

    if hours > 720:

        raise HTTPException(
            status_code=400,
            detail="Maximum history range is 720 hours"
        )

    devices = get_farmer_devices(
        db=db,
        farmer_id=farmer_id,
        plot_id=plot_id
    )

    # --------------------------------------------------------
    # Valid plot but no devices
    # --------------------------------------------------------

    if not devices:

        return {

            "status":
                "success",

            "farmer_id":
                farmer_id,

            "plot_id":
                plot_id,

            "language":
                lang,

            "hours":
                hours,

            "devices":
                []

        }

    start_time = (
        datetime.now(
            timezone.utc
        )
        -
        timedelta(
            hours=hours
        )
    )

    response_devices = []

    for device in devices:

        imei = device["imei"]

        if not imei:
            continue

        rows = (
            db.query(
                IoTSensorData
            )
            .filter(

                IoTSensorData.imei
                == imei,

                IoTSensorData.time
                >= start_time

            )
            .order_by(
                IoTSensorData.time.asc()
            )
            .all()
        )

        data = []

        for row in rows:

            data.append({

                "time":
                    row.time,

                "sensor":
                    row.sensor,

                "display_name":
                    sensor_display_name(
                        row.sensor,
                        lang
                    ),

                "value":
                    row.value

            })

        response_devices.append({

            "device_id":
                device[
                    "device_id"
                ],

            "device_type":
                device[
                    "device_type"
                ],

            "device_type_display":
                device_type_display_name(
                    device[
                        "device_type"
                    ],
                    lang
                ),

            "imei":
                imei,

            "farm_id":
                device[
                    "farm_id"
                ],

            "plot_id":
                device[
                    "plot_id"
                ],

            "data":
                data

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

        "hours":
            hours,

        "devices":
            response_devices

    }
