from typing import Literal

from pydantic import BaseModel


class IrrigationCommandRequest(BaseModel):

    actuator: Literal[
        "Pump_A",
        "Dosing_A",
        "Dosing_B",
        "Valve_A",
        "Valve_B",
        "Valve_C"
    ]

    state: Literal[
        0,
        1
    ]


class IrrigationStateRequest(BaseModel):

    state: Literal[
        0,
        1
    ]

    # Force MQTT retransmission even when the latest
    # telemetry already reports the requested state.
    force: bool = False


# ============================================================
# IRRIGATION CONTROL MODE
# ============================================================

from typing import Literal


class IrrigationModeRequest(BaseModel):
    mode: Literal[
        "manual",
        "auto",
        "timer"
    ]


# ============================================================
# IRRIGATION TIMER SCHEDULE
# ============================================================

class IrrigationTimerScheduleRequest(BaseModel):

    # HH:MM - example: "06:30"
    start_time: str

    # Irrigation duration
    duration_minutes: int

    # Python weekday numbers:
    # Monday=0 ... Sunday=6
    days_of_week: list[int] = [
        0, 1, 2, 3, 4, 5, 6
    ]

    enabled: bool = True


# ============================================================
# AUTO IRRIGATION SETTINGS
# ============================================================

class IrrigationAutomationSettingsRequest(BaseModel):
    min_moisture: float
    max_moisture: float
