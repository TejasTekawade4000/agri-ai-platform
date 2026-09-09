from datetime import datetime


def normalize_payload(payload):

    normalized_data = []

    for key, value in payload.items():

        normalized_data.append({
            "parameter_name": key,
            "parameter_value": value,
            "recorded_at": datetime.utcnow()
        })

    return normalized_data