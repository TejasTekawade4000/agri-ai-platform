import json
import uuid
from datetime import datetime, timezone

import paho.mqtt.client as mqtt

from app.models.irrigation_command import (
    IrrigationCommand
)

from app.models.irrigation_controller_telemetry import (
    IrrigationControllerTelemetry
)


MQTT_HOST = "127.0.0.1"
MQTT_PORT = 1883
MQTT_USERNAME = "admin"
MQTT_PASSWORD = "Simu@123"

MQTT_COMMAND_TOPIC = "command"


ALLOWED_ACTUATORS = {
    "Pump_A": "pump_a",
    "Dosing_A": "dosing_a",
    "Dosing_B": "dosing_b",
    "Valve_A": "valve_a",
    "Valve_B": "valve_b",
    "Valve_C": "valve_c",
}


def validate_actuator(
    actuator: str
):

    if actuator not in ALLOWED_ACTUATORS:

        raise ValueError(
            f"Unsupported actuator: {actuator}"
        )


def validate_state(
    state: int
):

    if state not in (
        0,
        1
    ):

        raise ValueError(
            "State must be 0 or 1"
        )


def get_latest_actuator_state(
    db,
    device_id: int,
    actuator: str
):

    validate_actuator(
        actuator
    )

    latest = (
        db.query(
            IrrigationControllerTelemetry
        )
        .filter(
            IrrigationControllerTelemetry.device_id
            == device_id
        )
        .order_by(
            IrrigationControllerTelemetry.event_time.desc()
        )
        .first()
    )

    if latest is None:

        return None

    column_name = (
        ALLOWED_ACTUATORS[
            actuator
        ]
    )

    return getattr(
        latest,
        column_name,
        None
    )


def build_mqtt_payload(
    actuator: str,
    state: int
):

    validate_actuator(
        actuator
    )

    validate_state(
        state
    )

    return {

        "cmd":
            "modbus",

        "type":
            "mb_wrreg",

        "reg":
            actuator,

        "data":
            str(state)
    }


def create_command_record(
    db,
    farmer_id: int,
    farm_id,
    plot_id,
    device_id: int,
    imei: str,
    actuator: str,
    state: int
):

    previous_state = (
        get_latest_actuator_state(
            db=db,
            device_id=device_id,
            actuator=actuator
        )
    )

    payload = (
        build_mqtt_payload(
            actuator=actuator,
            state=state
        )
    )

    command_uuid = str(
        uuid.uuid4()
    )

    record = IrrigationCommand(

        command_uuid=
            command_uuid,

        farmer_id=
            farmer_id,

        farm_id=
            farm_id,

        plot_id=
            plot_id,

        device_id=
            device_id,

        imei=
            imei,

        actuator=
            actuator,

        requested_state=
            state,

        previous_state=
            previous_state,

        mqtt_topic=
            MQTT_COMMAND_TOPIC,

        mqtt_payload=
            json.dumps(
                payload
            ),

        status=
            "pending"
    )

    db.add(
        record
    )

    db.commit()

    db.refresh(
        record
    )

    return (
        record,
        payload
    )


# ============================================================
# FAST MQTT COMMAND PUBLISHER
# ============================================================

_mqtt_client = None


def _on_connect(client, userdata, flags, reason_code, properties):
    print(
        f"IRRIGATION MQTT CONNECTED | "
        f"reason_code={reason_code}"
    )


def get_mqtt_client():
    """
    Reuse one MQTT connection instead of reconnecting for
    every farmer command.
    """

    global _mqtt_client

    if _mqtt_client is not None:
        try:
            if _mqtt_client.is_connected():
                return _mqtt_client
        except Exception:
            pass

    client = mqtt.Client(
        mqtt.CallbackAPIVersion.VERSION2
    )

    client.username_pw_set(
        MQTT_USERNAME,
        MQTT_PASSWORD
    )

    client.on_connect = _on_connect

    client.reconnect_delay_set(
        min_delay=1,
        max_delay=5
    )

    client.connect(
        MQTT_HOST,
        MQTT_PORT,
        30
    )

    client.loop_start()

    _mqtt_client = client

    return client


def publish_mqtt_command(payload):
    """
    Queue command immediately.

    Do NOT wait for physical telemetry confirmation here.
    Telemetry remains the source of truth for actual relay state.
    """

    global _mqtt_client

    try:

        client = get_mqtt_client()

        result = client.publish(
            MQTT_COMMAND_TOPIC,
            json.dumps(payload),
            qos=1
        )

        if result.rc != mqtt.MQTT_ERR_SUCCESS:
            raise RuntimeError(
                f"MQTT publish queue failed rc={result.rc}"
            )

        return result.mid

    except Exception:

        # Force fresh connection on next attempt.
        try:
            if _mqtt_client is not None:
                _mqtt_client.loop_stop()
                _mqtt_client.disconnect()
        except Exception:
            pass

        _mqtt_client = None

        raise


def execute_command(
    db,
    farmer_id: int,
    farm_id,
    plot_id,
    device_id: int,
    imei: str,
    actuator: str,
    state: int
):

    record, payload = (
        create_command_record(

            db=db,

            farmer_id=
                farmer_id,

            farm_id=
                farm_id,

            plot_id=
                plot_id,

            device_id=
                device_id,

            imei=
                imei,

            actuator=
                actuator,

            state=
                state
        )
    )

    try:

        publish_mqtt_command(
            payload
        )

        record.status = (
            "published"
        )

        record.published_at = (
            datetime.now(
                timezone.utc
            )
        )

        db.commit()

        db.refresh(
            record
        )

    except Exception as exc:

        record.status = (
            "failed"
        )

        record.failed_at = (
            datetime.now(
                timezone.utc
            )
        )

        record.failure_reason = (
            str(exc)
        )

        db.commit()

        raise

    return record
