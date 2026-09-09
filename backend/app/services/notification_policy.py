from datetime import datetime, time, timedelta
from zoneinfo import ZoneInfo


IST = ZoneInfo("Asia/Kolkata")

CRITICAL_SEVERITIES = {
    "critical",
}

SPRAY_RULE_PREFIXES = (
    "GW-",
)

SOIL_RULE_PREFIXES = (
    "SOIL-",
)


def now_ist():
    return datetime.now(IST)


def is_spray_rule(rule_code: str) -> bool:
    code = (rule_code or "").upper()
    return code.startswith(SPRAY_RULE_PREFIXES)


def is_soil_rule(rule_code: str) -> bool:
    code = (rule_code or "").upper()
    return code.startswith(SOIL_RULE_PREFIXES)


def in_spray_window(dt=None) -> bool:
    """
    Farmer-facing spray advisory windows:
      Morning: 06:00 <= time < 10:00
      Evening: 17:00 <= time < 19:00
    """
    dt = dt or now_ist()
    current = dt.time()

    morning = time(6, 0) <= current < time(10, 0)
    evening = time(17, 0) <= current < time(19, 0)

    return morning or evening


def is_critical(severity) -> bool:
    if severity is None:
        return False

    return str(severity).lower() in CRITICAL_SEVERITIES


def advisory_cooldown(rule_code: str) -> timedelta:
    """
    Farmer-facing advisory cooldown.
    Active-state duplicate suppression remains separate.
    """
    code = (rule_code or "").upper()

    if code.startswith("SOIL-"):
        return timedelta(hours=4)

    if code.startswith("GW-"):
        return timedelta(hours=4)

    return timedelta(hours=6)


def should_surface_rule(rule_code, severity, dt=None):
    """
    Event/rule evaluation always occurs.

    This function only decides whether the triggered event
    should become a farmer-facing advisory/alert.
    """

    if is_critical(severity):
        return True, "critical_immediate"

    if is_spray_rule(rule_code):
        if not in_spray_window(dt):
            return False, "outside_spray_window"

        return True, "spray_window"

    return True, "normal"


def daily_summary_window(dt=None):
    """
    Daily farm summary window:
      07:00 <= time < 11:00
    """
    dt = dt or now_ist()
    current = dt.time()

    return time(7, 0) <= current < time(11, 0)


def recently_surfaced_rule(
    db,
    advisory_model,
    event_model,
    rule_id,
    plot_id,
    cooldown,
):
    """
    Check whether the same rule already generated a
    farmer-facing advisory for the same plot within cooldown.
    """

    cutoff = datetime.now().replace(tzinfo=None) - cooldown

    existing = (
        db.query(advisory_model)
        .join(
            event_model,
            advisory_model.event_id == event_model.id
        )
        .filter(
            event_model.rule_id == rule_id,
            event_model.plot_id == plot_id,
            advisory_model.created_at >= cutoff,
        )
        .order_by(
            advisory_model.created_at.desc()
        )
        .first()
    )

    return existing is not None
