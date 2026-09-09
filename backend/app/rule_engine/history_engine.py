from datetime import datetime, timedelta

from app.models.sensor_reading_processed import (
    SensorReadingProcessed
)


# =====================================================
# GET PARAMETER HISTORY
# =====================================================

def get_parameter_history(

    db,

    device_id,

    parameter_name,

    hours
):

    start_time = (

        datetime.utcnow()

        - timedelta(hours=hours)
    )

    return db.query(
        SensorReadingProcessed
    ).filter(

        SensorReadingProcessed.device_id == device_id,

        SensorReadingProcessed.parameter_name == parameter_name,

        SensorReadingProcessed.recorded_at >= start_time

    ).order_by(
        SensorReadingProcessed.recorded_at.asc()
    ).all()


# =====================================================
# AVERAGE VALUE
# =====================================================

def get_average_value(

    db,

    device_id,

    parameter_name,

    hours
):

    readings = get_parameter_history(

        db,

        device_id,

        parameter_name,

        hours
    )

    values = [

        r.numeric_value

        for r in readings

        if r.numeric_value is not None
    ]

    if not values:

        return None

    return round(

        sum(values) / len(values),

        2
    )


# =====================================================
# MIN VALUE
# =====================================================

def get_min_value(

    db,

    device_id,

    parameter_name,

    hours
):

    readings = get_parameter_history(

        db,

        device_id,

        parameter_name,

        hours
    )

    values = [

        r.numeric_value

        for r in readings

        if r.numeric_value is not None
    ]

    if not values:

        return None

    return min(values)


# =====================================================
# MAX VALUE
# =====================================================

def get_max_value(

    db,

    device_id,

    parameter_name,

    hours
):

    readings = get_parameter_history(

        db,

        device_id,

        parameter_name,

        hours
    )

    values = [

        r.numeric_value

        for r in readings

        if r.numeric_value is not None
    ]

    if not values:

        return None

    return max(values)


# =====================================================
# DURATION ABOVE THRESHOLD
# =====================================================

def check_duration_above(

    db,

    device_id,

    parameter_name,

    threshold,

    hours
):

    readings = get_parameter_history(

        db,

        device_id,

        parameter_name,

        hours
    )

    if not readings:

        return False

    for reading in readings:

        if reading.numeric_value is None:

            continue

        if reading.numeric_value <= threshold:

            return False

    return True


# =====================================================
# DURATION BELOW THRESHOLD
# =====================================================

def check_duration_below(

    db,

    device_id,

    parameter_name,

    threshold,

    hours
):

    readings = get_parameter_history(

        db,

        device_id,

        parameter_name,

        hours
    )

    if not readings:

        return False

    for reading in readings:

        if reading.numeric_value is None:

            continue

        if reading.numeric_value >= threshold:

            return False

    return True