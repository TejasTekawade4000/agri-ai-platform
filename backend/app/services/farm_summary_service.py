from datetime import datetime
from zoneinfo import ZoneInfo

from app.services.notification_policy import daily_summary_window


IST = ZoneInfo("Asia/Kolkata")


def moisture_status(value):
    if value is None:
        return "unavailable"

    value = float(value)

    if value < 35:
        return "low"

    if value >= 65:
        return "high"

    return "adequate"


def build_farm_summary(context):
    crop = context.get("crop") or "Crop"
    stage = context.get("current_stage") or "current growth stage"
    day = context.get("current_day")

    moisture = context.get("soil_moisture")
    moisture_label = moisture_status(moisture)

    parts = []

    if day is not None:
        parts.append(
            f"{crop} is in {stage} stage on day {day}."
        )
    else:
        parts.append(
            f"{crop} is currently in {stage} stage."
        )

    if moisture is not None:
        parts.append(
            f"Soil moisture is {moisture_label} at "
            f"{float(moisture):.1f}%."
        )

    if moisture is not None:
        moisture = float(moisture)

        if moisture < 35:
            parts.append(
                "Irrigation demand is currently high."
            )
        elif moisture >= 65:
            parts.append(
                "Additional irrigation is not currently required."
            )
        else:
            parts.append(
                "Soil moisture is within the configured irrigation band."
            )

    return " ".join(parts)


def can_generate_daily_summary(dt=None):
    dt = dt or datetime.now(IST)
    return daily_summary_window(dt)
