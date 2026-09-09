from datetime import datetime, timedelta

from app.models.sensor_reading_processed import (
    SensorReadingProcessed
)


def check_duration_condition(

    db,

    device_id,

    parameter_name,

    threshold,

    duration_hours
):

    cutoff_time = (
        datetime.utcnow()
        - timedelta(hours=duration_hours)
    )

    readings = db.query(
        SensorReadingProcessed
    ).filter(

        SensorReadingProcessed.device_id
        == device_id,

        SensorReadingProcessed.parameter_name
        == parameter_name,

        SensorReadingProcessed.recorded_at
        >= cutoff_time

    ).all()

    if not readings:

        return False

    # ALL readings must satisfy threshold

    for reading in readings:

        value = reading.numeric_value

        if value is None:

            return False

        if value <= threshold:

            return False

    return True