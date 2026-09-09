from sqlalchemy import desc

from app.models.sensor_reading_processed import (
    SensorReadingProcessed
)


def get_latest_sensor_values(
    db,
    device_id
):

    readings = db.query(
        SensorReadingProcessed
    ).filter(
        SensorReadingProcessed.device_id == device_id
    ).order_by(
        desc(
            SensorReadingProcessed.recorded_at
        )
    ).all()

    sensor_context = {}

    # =================================================
    # STORE LATEST SENSOR TIMESTAMP
    # =================================================

    if readings:

        sensor_context[
            "last_sensor_timestamp"
        ] = readings[0].recorded_at

    # =================================================
    # TAKE ONLY LATEST VALUE OF EACH PARAMETER
    # =================================================

    for reading in readings:

        parameter = reading.parameter_name

        if parameter not in sensor_context:

            # TEXT VALUE

            if reading.text_value is not None:

                sensor_context[
                    parameter
                ] = reading.text_value

            # NUMERIC VALUE

            else:

                sensor_context[
                    parameter
                ] = reading.numeric_value

    # =================================================
    # TEMP WATER PARAMETER MAPPING
    # DEVELOPMENT ONLY
    # =================================================

    if "soil_ph" in sensor_context:

        sensor_context[
            "water_ph"
        ] = sensor_context["soil_ph"]

    if "soil_ec" in sensor_context:

        sensor_context[
            "water_ec"
        ] = sensor_context["soil_ec"]

    # =================================================
    # TEMP NIGHT PARAMETER MAPPING
    # DEVELOPMENT ONLY
    # =================================================

    if "temperature" in sensor_context:

        sensor_context[
            "night_temperature"
        ] = sensor_context["temperature"]

    if "humidity" in sensor_context:

        sensor_context[
            "night_humidity"
        ] = sensor_context["humidity"]

    if "soil_tem" in sensor_context:

        sensor_context[
            "night_soil_temperature"
        ] = sensor_context["soil_tem"]

    return sensor_context