
import time
import logging

from datetime import (
    datetime,
    timedelta
)

from app.db.database import (
    SessionLocal
)

from app.models.irrigation_timer_schedule import (
    IrrigationTimerSchedule
)

from app.models.irrigation_control_mode import (
    IrrigationControlMode
)

from app.services.irrigation_command_service import (
    execute_command
)


logging.basicConfig(
    level=logging.INFO,
    format=(
        "%(asctime)s "
        "[%(levelname)s] "
        "%(message)s"
    )
)


POLL_SECONDS = 1


# ============================================================
# EXECUTE TIMER ON
# ============================================================

def timer_irrigation_on(
    db,
    schedule
):

    logging.warning(
        "TIMER IRRIGATION START | "
        f"device={schedule.device_id} | "
        f"imei={schedule.imei}"
    )

    # Valves first, then pump

    for actuator in (
        "Valve_A",
        "Valve_B",
        "Pump_A"
    ):

        try:

            execute_command(

                db=db,

                farmer_id=
                    schedule.farmer_id,

                farm_id=
                    schedule.farm_id,

                plot_id=
                    schedule.plot_id,

                device_id=
                    schedule.device_id,

                imei=
                    schedule.imei,

                actuator=
                    actuator,

                state=
                    1
            )

            logging.warning(
                "TIMER COMMAND SENT | "
                f"{actuator}=1"
            )

        except Exception as exc:

            logging.exception(
                "TIMER ON COMMAND FAILED | "
                f"actuator={actuator} | "
                f"error={exc}"
            )


# ============================================================
# EXECUTE TIMER OFF
# ============================================================

def timer_irrigation_off(
    db,
    schedule
):

    logging.warning(
        "TIMER IRRIGATION STOP | "
        f"device={schedule.device_id} | "
        f"imei={schedule.imei}"
    )

    # Pump first, then valves

    for actuator in (
        "Pump_A",
        "Valve_A",
        "Valve_B"
    ):

        try:

            execute_command(

                db=db,

                farmer_id=
                    schedule.farmer_id,

                farm_id=
                    schedule.farm_id,

                plot_id=
                    schedule.plot_id,

                device_id=
                    schedule.device_id,

                imei=
                    schedule.imei,

                actuator=
                    actuator,

                state=
                    0
            )

            logging.warning(
                "TIMER COMMAND SENT | "
                f"{actuator}=0"
            )

        except Exception as exc:

            logging.exception(
                "TIMER OFF COMMAND FAILED | "
                f"actuator={actuator} | "
                f"error={exc}"
            )


# ============================================================
# PROCESS ONE SCHEDULE
# ============================================================

def process_schedule(
    db,
    schedule,
    now
):

    mode_row = (
        db.query(
            IrrigationControlMode
        )
        .filter(
            IrrigationControlMode.device_id
            == schedule.device_id
        )
        .first()
    )

    mode = (
        str(
            mode_row.mode
        ).lower()
        if mode_row
        else "manual"
    )

    # ========================================================
    # MODE CHANGED AWAY FROM TIMER WHILE ACTIVE
    # ========================================================

    if mode != "timer":

        if schedule.active_until is not None:

            logging.warning(
                "TIMER MODE EXIT DETECTED | "
                f"device={schedule.device_id} | "
                f"mode={mode} | "
                "forcing irrigation OFF"
            )

            timer_irrigation_off(
                db,
                schedule
            )

            schedule.active_until = None

            db.commit()

        return

    # ========================================================
    # TIMER DISABLED
    # ========================================================

    if not schedule.enabled:

        if schedule.active_until is not None:

            timer_irrigation_off(
                db,
                schedule
            )

            schedule.active_until = None

            db.commit()

        return

    # ========================================================
    # ACTIVE TIMER EXPIRED
    # ========================================================

    if schedule.active_until is not None:

        active_until = (
            schedule.active_until
        )

        if (
            active_until.tzinfo is None
        ):

            active_until = (
                active_until.replace(
                    tzinfo=now.tzinfo
                )
            )

        if now >= active_until:

            timer_irrigation_off(
                db,
                schedule
            )

            schedule.active_until = None

            db.commit()

        return

    # ========================================================
    # CHECK TODAY
    # Monday=0 ... Sunday=6
    # ========================================================

    configured_days = {

        int(x)

        for x in
        schedule.days_of_week.split(",")

        if x.strip() != ""
    }

    if (
        now.weekday()
        not in configured_days
    ):

        return

    # ========================================================
    # PREVENT DUPLICATE START
    # ========================================================

    if (
        schedule.last_started_on
        ==
        now.date()
    ):

        return

    # ========================================================
    # START TIME CHECK
    # ========================================================

    start = (
        schedule.start_time
    )

    if (
        now.hour == start.hour
        and
        now.minute == start.minute
    ):

        logging.warning(
            "TIMER START CONDITION MATCHED | "
            f"device={schedule.device_id} | "
            f"time={start}"
        )

        timer_irrigation_on(
            db,
            schedule
        )

        schedule.last_started_on = (
            now.date()
        )

        schedule.active_until = (
            now
            +
            timedelta(
                minutes=
                    schedule.duration_minutes
            )
        )

        db.commit()

        logging.warning(
            "TIMER ACTIVE | "
            f"device={schedule.device_id} | "
            f"until={schedule.active_until}"
        )


# ============================================================
# WORKER LOOP
# ============================================================

def run():

    logging.info(
        "IRRIGATION TIMER WORKER STARTED"
    )

    while True:

        db = SessionLocal()

        try:

            now = (
                datetime.now()
                .astimezone()
            )

            schedules = (
                db.query(
                    IrrigationTimerSchedule
                )
                .all()
            )

            for schedule in schedules:

                try:

                    process_schedule(
                        db,
                        schedule,
                        now
                    )

                except Exception as exc:

                    logging.exception(
                        "TIMER SCHEDULE ERROR | "
                        f"device={schedule.device_id} | "
                        f"error={exc}"
                    )

                    db.rollback()

        except Exception as exc:

            logging.exception(
                "TIMER WORKER ERROR | "
                f"{exc}"
            )

            db.rollback()

        finally:

            db.close()

        time.sleep(
            POLL_SECONDS
        )


if __name__ == "__main__":

    run()
