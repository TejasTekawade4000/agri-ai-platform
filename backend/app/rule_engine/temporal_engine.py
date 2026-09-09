from datetime import datetime

def enrich_temporal_context(context):

    now = datetime.now()

    context["current_hour"] = now.hour

    context["is_day"] = (
        6 <= now.hour < 18
    )

    context["is_night"] = (
        not context["is_day"]
    )

    return context