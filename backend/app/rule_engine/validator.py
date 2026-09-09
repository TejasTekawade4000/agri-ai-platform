print("VALIDATOR FILE LOADED")


# ==================================================
# TEXT PARAMETERS
# ==================================================

TEXT_VALIDATION_RULES = {

    "wind_direction": [

        "North",
        "North-East",
        "East",
        "South-East",
        "South",
        "South-West",
        "West",
        "North-West"
    ]
}


# ==================================================
# NUMERIC PARAMETERS
# ==================================================

VALIDATION_RULES = {

    "humidity": (0, 100),

    "temperature": (-10, 65),

    "soil_moisture": (0, 100),

    "soil_ph": (0, 14),

    "soil_ec": (0, 10000),

    "soil_tem": (-10, 100),

    "nitrogen": (0, 100),

    "phosphorus": (0, 100),

    "potassium": (0, 100),

    "wind_speed": (0, 200),

    "wind_angle": (0, 360),

    "rain_gauge": (0, 300),

    "uv_light": (0, 2000000),

    "water_ph": (0, 14),

    "water_ec": (0, 10000),

    "night_temperature": (-10, 65),

    "night_humidity": (0, 100),

    "night_soil_temperature": (-10, 100),

    "germination_count": (0, 100),

    "light_intensity": (0, 200000),

    "low_light_days": (0, 365)
}


# ==================================================
# VALIDATOR
# ==================================================

def validate_context(context):

    validation_errors = []

    cleaned_context = context.copy()

    # =============================================
    # TEXT FIELD VALIDATION
    # =============================================

    for parameter, allowed_values in TEXT_VALIDATION_RULES.items():

        if parameter not in cleaned_context:

            continue

        value = cleaned_context[parameter]

        if value not in allowed_values:

            validation_errors.append(
                f"{parameter}: invalid value '{value}'"
            )

    # =============================================
    # NUMERIC FIELD VALIDATION
    # =============================================

    for parameter, limits in VALIDATION_RULES.items():

        if parameter not in cleaned_context:

            continue

        value = cleaned_context[parameter]

        if value is None:

            validation_errors.append(
                f"{parameter}: null value"
            )

            continue

        try:

            min_value, max_value = limits

            if value < min_value or value > max_value:

                validation_errors.append(

                    f"{parameter}: value {value} outside valid range ({min_value}-{max_value})"
                )

                cleaned_context.pop(
                    parameter,
                    None
                )

        except Exception:

            validation_errors.append(
                f"{parameter}: invalid type"
            )

    return cleaned_context, validation_errors