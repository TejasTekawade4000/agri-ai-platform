from datetime import datetime, time
from zoneinfo import ZoneInfo

from app.db.database import SessionLocal
from app.models.advisory import Advisory
from app.notification_engine.alert_engine import create_alert
from app.models.event import Event
from app.models.active_rule_state import ActiveRuleState
from app.models.rule import Rule
from app.models.sensor_reading_processed import SensorReadingProcessed
from app.services.farm_summary_service import build_farm_summary
from app.rule_engine.context_engine import build_sensor_context

IST = ZoneInfo("Asia/Kolkata")


def already_created_today(db, plot_id):
    now = datetime.now(IST)

    start = datetime(
        now.year,
        now.month,
        now.day,
        0, 0, 0
    )

    end = datetime(
        now.year,
        now.month,
        now.day,
        23, 59, 59
    )

    return (
        db.query(Advisory)
        .filter(
            Advisory.plot_id == plot_id,
            Advisory.advisory_type == "daily_farm_summary",
            Advisory.created_at >= start,
            Advisory.created_at <= end,
        )
        .first()
        is not None
    )


def append_active_rule_summary(db, plot_id, message):
    rows = (
        db.query(Rule.rule_code, Rule.name)
        .join(
            ActiveRuleState,
            ActiveRuleState.rule_id == Rule.id
        )
        .filter(
            ActiveRuleState.plot_id == plot_id,
            ActiveRuleState.is_active == True,
        )
        .all()
    )

    relevant = []

    for rule_code, name in rows:
        code = (rule_code or "").upper()

        # Ignore unvalidated water-quality rules.
        if code.startswith("WATER-"):
            continue

        relevant.append(name)

    if relevant:
        message += (
            " Current field attention areas: "
            + ", ".join(relevant[:3])
            + "."
        )

    return message


def run():
    now = datetime.now(IST)

    if not (
        time(7, 0) <= now.time() < time(11, 0)
    ):
        print("Outside daily summary window")
        return

    db = SessionLocal()

    try:
        farmer_id = 1
        plot_id = 1

        if already_created_today(db, plot_id):
            print("Daily summary already created")
            return

        # Device 2 gives the freshest soil values.
        context = build_sensor_context(
            db,
            2
        )

        if not context:
            print("No farm context available")
            return

        # Merge the latest processed Device 2 sensor values.
        # This mirrors the sensor rule processor and keeps the
        # irrigation controller as the soil-data source.
        latest_rows = (
            db.query(SensorReadingProcessed)
            .filter(
                SensorReadingProcessed.device_id == 2
            )
            .order_by(
                SensorReadingProcessed.recorded_at.desc()
            )
            .all()
        )

        latest_sensor_values = {}

        for row in latest_rows:
            if row.parameter_name not in latest_sensor_values:
                latest_sensor_values[row.parameter_name] = (
                    row.parameter_value
                )

        context = {
            **context,
            **latest_sensor_values,
            "source_type": "irrigation_controller",
        }

        print(
            "DAILY SUMMARY CONTEXT:",
            {
                "crop": context.get("crop"),
                "current_stage": context.get("current_stage"),
                "current_day": context.get("current_day"),
                "soil_moisture": context.get("soil_moisture"),
                "soil_tem": context.get("soil_tem"),
                "soil_ec": context.get("soil_ec"),
                "soil_ph": context.get("soil_ph"),
            }
        )

        message = build_farm_summary(context)

        message = append_active_rule_summary(
            db,
            plot_id,
            message
        )

        advisory = Advisory(
            event_id=None,
            plot_id=plot_id,
            advisory_type="daily_farm_summary",
            title="Today's Farm Condition Summary",
            message=message,
            status="active",
            created_at=datetime.now(),
        )

        db.add(advisory)
        db.flush()
        db.refresh(advisory)

        # Commit advisory first because create_alert()
        # creates the Alert, NotificationQueue entry and
        # realtime websocket broadcast.
        db.commit()
        db.refresh(advisory)

        create_alert(
            db=db,
            farmer_id=farmer_id,
            advisory=advisory
        )

        print(
            f"Daily farm summary created "
            f"| advisory_id={advisory.id}"
        )

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()


if __name__ == "__main__":
    run()
