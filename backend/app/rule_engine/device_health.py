from datetime import datetime, timezone


def check_device_health(context):

    warnings = []

    timestamp = context.get(
        "last_sensor_timestamp"
    )

    if not timestamp:

        warnings.append(
            "CRITICAL: Sensor timestamp unavailable"
        )

        return warnings

    # PostgreSQL timestamps are UTC-aware
    now = datetime.now(timezone.utc)

    # Safety: normalize legacy naive timestamps
    if timestamp.tzinfo is None:
        timestamp = timestamp.replace(
            tzinfo=timezone.utc
        )

    age_minutes = (
        now - timestamp
    ).total_seconds() / 60

    if age_minutes < 0:
        warnings.append(
            "WARNING: Sensor timestamp is in the future"
        )
        return warnings

    if age_minutes < 70:
        return warnings

    if age_minutes < 120:
        warnings.append(
            f"WARNING: Last sensor update "
            f"{int(age_minutes)} minutes ago"
        )
        return warnings

    if age_minutes < 360:
        warnings.append(
            f"CRITICAL: No sensor update for "
            f"{int(age_minutes)} minutes"
        )
        return warnings

    warnings.append(
        f"DEVICE OFFLINE: No sensor update for "
        f"{int(age_minutes)} minutes"
    )

    return warnings
