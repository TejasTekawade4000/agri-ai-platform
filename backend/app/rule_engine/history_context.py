from app.rule_engine.history_config import (
    HISTORY_PARAMETERS
)

from app.rule_engine.history_engine import (
    get_average_value
)


def enrich_history_context(

    db,

    context
):

    device_id = context.get(
        "device_id"
    )

    if not device_id:

        return context

    for parameter, config in HISTORY_PARAMETERS.items():

        avg_hours = config[
            "average_hours"
        ]

        context[
            f"{parameter}_avg_{avg_hours}h"
        ] = get_average_value(

            db,

            device_id,

            parameter,

            avg_hours
        )

    return context