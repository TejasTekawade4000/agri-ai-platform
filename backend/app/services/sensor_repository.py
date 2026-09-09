from app.models.device_master import DeviceMaster
from app.models.iot_sensor_data import IoTSensorData


class SensorRepository:

    @staticmethod
    def get_latest_sensor_values(
        db,
        device_id
    ):

        device = (
            db.query(DeviceMaster)
            .filter(DeviceMaster.id == device_id)
            .first()
        )

        if device is None:
            return {}

        # PostgreSQL DISTINCT ON.
        # Fetch ONLY latest row for every sensor.
        readings = (
            db.query(IoTSensorData)
            .filter(
                IoTSensorData.imei == device.imei
            )
            .distinct(
                IoTSensorData.sensor
            )
            .order_by(
                IoTSensorData.sensor,
                IoTSensorData.time.desc()
            )
            .all()
        )

        sensor_context = {}

        latest_timestamp = None

        for reading in readings:

            if (
                latest_timestamp is None
                or reading.time > latest_timestamp
            ):
                latest_timestamp = reading.time

            value = reading.value

            try:
                value = float(value)
            except (TypeError, ValueError):
                pass

            sensor_context[reading.sensor] = value

        if latest_timestamp is not None:
            sensor_context[
                "last_sensor_timestamp"
            ] = latest_timestamp

        # Temporary compatibility mappings

        if "soil_ph" in sensor_context:
            sensor_context["water_ph"] = \
                sensor_context["soil_ph"]

        if "soil_ec" in sensor_context:
            sensor_context["water_ec"] = \
                sensor_context["soil_ec"]

        if "temperature" in sensor_context:
            sensor_context["night_temperature"] = \
                sensor_context["temperature"]

        if "humidity" in sensor_context:
            sensor_context["night_humidity"] = \
                sensor_context["humidity"]

        if "soil_tem" in sensor_context:
            sensor_context["night_soil_temperature"] = \
                sensor_context["soil_tem"]

        return sensor_context
