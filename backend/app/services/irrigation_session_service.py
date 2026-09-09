from sqlalchemy import text


def format_duration(
    seconds
):

    if seconds is None:

        return None

    seconds = max(
        int(seconds),
        0
    )

    hours = seconds // 3600

    minutes = (
        seconds % 3600
    ) // 60

    secs = seconds % 60

    if hours > 0:

        return (
            f"{hours:02d}h "
            f"{minutes:02d}m"
        )

    if minutes > 0:

        return (
            f"{minutes:02d}m "
            f"{secs:02d}s"
        )

    return f"{secs}s"


# ============================================================
# CURRENT IRRIGATION SESSION
# ============================================================

def get_current_irrigation_session(
    db,
    device_id
):

    sql = text(
        """
        WITH ordered AS
        (
            SELECT
                event_time,

                pump_a,
                dosing_a,
                dosing_b,

                valve_a,
                valve_b,
                valve_c,

                water_level,
                water_ph,
                water_ec,

                LAG(pump_a) OVER (
                    ORDER BY event_time
                ) AS previous_pump_state

            FROM irrigation_controller_telemetry

            WHERE device_id = :device_id
        ),

        transitions AS
        (
            SELECT
                *

            FROM ordered

            WHERE
                previous_pump_state IS NULL

                OR

                pump_a
                <> previous_pump_state
        ),

        latest AS
        (
            SELECT
                *

            FROM ordered

            ORDER BY event_time DESC

            LIMIT 1
        ),

        current_start AS
        (
            SELECT
                MAX(event_time) AS started_at

            FROM transitions

            WHERE pump_a = 1
        )

        SELECT

            l.event_time
                AS latest_seen,

            l.pump_a,

            l.dosing_a,
            l.dosing_b,

            l.valve_a,
            l.valve_b,
            l.valve_c,

            l.water_level,
            l.water_ph,
            l.water_ec,

            CASE

                WHEN l.pump_a = 1

                THEN cs.started_at

                ELSE NULL

            END AS started_at

        FROM latest l

        CROSS JOIN current_start cs
        """
    )

    row = (
        db.execute(
            sql,
            {
                "device_id":
                    device_id
            }
        )
        .mappings()
        .first()
    )

    if not row:

        return {

            "system_state":
                "UNKNOWN",

            "is_running":
                False,

            "started_at":
                None,

            "running_seconds":
                None,

            "running_duration":
                None,

            "last_seen":
                None,

            "currently_active":
                {}
        }

    is_running = (
        row["pump_a"] == 1
    )

    started_at = (
        row["started_at"]
        if is_running
        else None
    )

    running_seconds = None

    if (
        is_running
        and started_at is not None
        and row["latest_seen"] is not None
    ):

        running_seconds = (
            row["latest_seen"]
            -
            started_at
        ).total_seconds()

    return {

        "system_state":
            (
                "ON"
                if is_running
                else "OFF"
            ),

        "is_running":
            is_running,

        "started_at":
            started_at,

        "running_seconds":
            (
                int(running_seconds)
                if running_seconds is not None
                else None
            ),

        "running_duration":
            format_duration(
                running_seconds
            ),

        "last_seen":
            row["latest_seen"],

        "currently_active": {

            "pump_a":
                row["pump_a"],

            "dosing_a":
                row["dosing_a"],

            "dosing_b":
                row["dosing_b"],

            "valve_a":
                row["valve_a"],

            "valve_b":
                row["valve_b"],

            "valve_c":
                row["valve_c"]
        },

        "water": {

            "level":
                row["water_level"],

            "ph_raw":
                row["water_ph"],

            "ec_raw":
                row["water_ec"]
        }
    }


# ============================================================
# LAST COMPLETED IRRIGATION SESSION
# ============================================================

def get_last_completed_irrigation_session(
    db,
    device_id
):

    sql = text(
        """
        WITH ordered AS
        (
            SELECT
                event_time,
                pump_a,

                LAG(pump_a) OVER (
                    ORDER BY event_time
                ) AS previous_state

            FROM irrigation_controller_telemetry

            WHERE device_id = :device_id
        ),

        transitions AS
        (
            SELECT
                event_time,
                pump_a,

                LEAD(event_time) OVER (
                    ORDER BY event_time
                ) AS next_transition_time,

                LEAD(pump_a) OVER (
                    ORDER BY event_time
                ) AS next_state

            FROM ordered

            WHERE
                previous_state IS NULL

                OR

                pump_a <> previous_state
        ),

        last_session AS
        (
            SELECT

                event_time
                    AS started_at,

                next_transition_time
                    AS ended_at

            FROM transitions

            WHERE
                pump_a = 1

                AND next_state = 0

                AND next_transition_time
                    IS NOT NULL

            ORDER BY event_time DESC

            LIMIT 1
        )

        SELECT

            ls.started_at,
            ls.ended_at,

            EXTRACT(
                EPOCH FROM (
                    ls.ended_at
                    -
                    ls.started_at
                )
            ) AS duration_seconds,

            MAX(t.dosing_a)
                AS dosing_a_used,

            MAX(t.dosing_b)
                AS dosing_b_used,

            MAX(t.valve_a)
                AS valve_a_used,

            MAX(t.valve_b)
                AS valve_b_used,

            MAX(t.valve_c)
                AS valve_c_used

        FROM last_session ls

        JOIN irrigation_controller_telemetry t

            ON t.device_id = :device_id

            AND t.event_time
                >= ls.started_at

            AND t.event_time
                <= ls.ended_at

        GROUP BY
            ls.started_at,
            ls.ended_at
        """
    )

    row = (
        db.execute(
            sql,
            {
                "device_id":
                    device_id
            }
        )
        .mappings()
        .first()
    )

    if not row:

        return None

    duration_seconds = (
        row["duration_seconds"]
    )

    return {

        "started_at":
            row["started_at"],

        "ended_at":
            row["ended_at"],

        "duration_seconds":
            (
                int(duration_seconds)
                if duration_seconds
                is not None
                else None
            ),

        "duration":
            format_duration(
                duration_seconds
            ),

        "used_during_session": {

            "dosing_a":
                bool(
                    row["dosing_a_used"]
                ),

            "dosing_b":
                bool(
                    row["dosing_b_used"]
                ),

            "valve_a":
                bool(
                    row["valve_a_used"]
                ),

            "valve_b":
                bool(
                    row["valve_b_used"]
                ),

            "valve_c":
                bool(
                    row["valve_c_used"]
                )
        }
    }


# ============================================================
# COMPLETE IRRIGATION SUMMARY
# ============================================================

def get_irrigation_summary(
    db,
    device_id
):

    return {

        "current_session":
            get_current_irrigation_session(
                db=db,
                device_id=device_id
            ),

        "last_session":
            get_last_completed_irrigation_session(
                db=db,
                device_id=device_id
            )
    }
