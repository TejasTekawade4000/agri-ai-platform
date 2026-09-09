from datetime import datetime, timedelta, timezone

from app.db.database import SessionLocal

from app.models.sensor_reading_processed import SensorReadingProcessed

from app.models.device_master import DeviceMaster

from app.rule_engine.evaluator import run_rule_engine

from app.rule_engine.context_engine import build_sensor_context


def process_sensor_data():

    db = SessionLocal()

    try:

        ten_minutes_ago = datetime.now(timezone.utc) - timedelta(minutes=10)

        readings = db.query(SensorReadingProcessed).filter(
            SensorReadingProcessed.recorded_at >= ten_minutes_ago
        ).all()

        device_data = {}

        for reading in readings:

            if reading.device_id not in device_data:

                device_data[reading.device_id] = {}

            device_data[reading.device_id][reading.parameter_name] = reading.parameter_value

        for device_id, sensor_values in device_data.items():

            context = build_sensor_context(
                db,
                device_id
            )

            if not context:

                continue

            source_type = (
                "irrigation_controller"
                if device_id == 2
                else "weather_station"
            )

            full_context = {
                **context,
                **sensor_values,
                "source_type": source_type,
            }

            print("\n===================================")

            print("DEVICE:", device_id)

            print("CONTEXT:", full_context)

            results = run_rule_engine(
                db,
                full_context
            )

            print("RULE RESULTS:", results)

            print("===================================\n")

    finally:

        db.close()


if __name__ == "__main__":

    process_sensor_data()