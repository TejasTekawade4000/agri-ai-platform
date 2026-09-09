from datetime import datetime, timedelta

from app.models.sensor_reading_processed import (
    SensorReadingProcessed
)


def check_sensor_frozen(

    db,

    device_id,

    parameter_name,

    hours=6
):

    cutoff = (

        datetime.utcnow()

        - timedelta(hours=hours)
    )

    readings = db.query(
        SensorReadingProcessed
    ).filter(

        SensorReadingProcessed.device_id
        == device_id,

        SensorReadingProcessed.parameter_name
        == parameter_name,

        SensorReadingProcessed.recorded_at
        >= cutoff

    ).all()

    values = [

        r.numeric_value

        for r in readings

        if r.numeric_value is not None
    ]

    if len(values) < 5:

        return False

    return len(set(values)) == 1

def check_sensor_quality(

    db,

    context
):

    issues = []

    device_id = context.get(
        "device_id"
    )

    frozen_parameters = [

        "temperature",

        "humidity",

        "soil_moisture",

        "soil_ph",

        "soil_ec"
    ]

    for parameter in frozen_parameters:

        if check_sensor_frozen(

            db,

            device_id,

            parameter
        ):

            issues.append(
                f"{parameter} sensor frozen"
            )

    if issues:

        return {

            "status": "WARNING",

            "issues": issues
        }

    return {

        "status": "GOOD",

        "issues": []
    }