from datetime import date


def enrich_stage_rule_context(
    context,
    crop_cycle
):

    # ==================================================
    # DAYS UNTIL EXPECTED HARVEST
    # ==================================================

    days_to_harvest = None

    if (
        crop_cycle
        and
        crop_cycle.expected_harvest_date
    ):

        days_to_harvest = max(
            (
                crop_cycle.expected_harvest_date
                - date.today()
            ).days,
            0
        )

    context[
        "days_to_harvest"
    ] = days_to_harvest


    # ==================================================
    # SENSOR ALIASES
    # ==================================================

    context[
        "light_intensity"
    ] = context.get(
        "uv_light"
    )


    # ==================================================
    # MANUAL / FIELD OBSERVATIONS
    #
    # These must NEVER be fabricated.
    # Until submitted by farmer/agronomist/frontend,
    # keep them False/None.
    # ==================================================

    context.setdefault(
        "dead_hearts",
        False
    )

    context.setdefault(
        "crawler_hoppers",
        False
    )

    context.setdefault(
        "stalk_borer_damage",
        False
    )

    context.setdefault(
        "germination_count",
        None
    )

    context.setdefault(
        "rain_forecast_6h",
        False
    )

    context.setdefault(
        "leaf_wetness_high",
        False
    )

    return context
