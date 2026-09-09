SUPPORTED_LANGUAGES = {"en", "mr"}


def normalize_language(language):
    language = (language or "en").strip().lower()

    if language not in SUPPORTED_LANGUAGES:
        return "en"

    return language


SENSOR_LABELS = {
    "temperature": {
        "en": "Temperature",
        "mr": "तापमान"
    },
    "humidity": {
        "en": "Humidity",
        "mr": "आर्द्रता"
    },
    "soil_moisture": {
        "en": "Soil Moisture",
        "mr": "मातीतील ओलावा"
    },
    "soil_temperature": {
        "en": "Soil Temperature",
        "mr": "मातीचे तापमान"
    },
    "soil_tem": {
        "en": "Soil Temperature",
        "mr": "मातीचे तापमान"
    },
    "soil_ec": {
        "en": "Soil EC",
        "mr": "मातीची विद्युत चालकता"
    },
    "soil_ph": {
        "en": "Soil pH",
        "mr": "मातीचा pH"
    },
    "nitrogen": {
        "en": "Nitrogen",
        "mr": "नायट्रोजन"
    },
    "phosphorus": {
        "en": "Phosphorus",
        "mr": "फॉस्फरस"
    },
    "potassium": {
        "en": "Potassium",
        "mr": "पोटॅशियम"
    },
    "wind_speed": {
        "en": "Wind Speed",
        "mr": "वाऱ्याचा वेग"
    },
    "wind_direction": {
        "en": "Wind Direction",
        "mr": "वाऱ्याची दिशा"
    },
    "wind_angle": {
        "en": "Wind Angle",
        "mr": "वाऱ्याचा कोन"
    },
    "uv_light": {
        "en": "UV Light",
        "mr": "अतिनील प्रकाश"
    },
    "water_level": {
        "en": "Water Level",
        "mr": "पाण्याची पातळी"
    },
    "water_ph": {
        "en": "Water pH",
        "mr": "पाण्याचा pH"
    },
    "water_ec": {
        "en": "Water EC",
        "mr": "पाण्याची विद्युत चालकता"
    }
}


STAGE_LABELS = {
    "GERMINATION": {
        "en": "Germination",
        "mr": "उगवण अवस्था"
    },
    "TILLERING": {
        "en": "Tillering",
        "mr": "फुटवे अवस्था"
    },
    "GRAND_GROWTH": {
        "en": "Grand Growth",
        "mr": "जोमदार वाढ अवस्था"
    },
    "MATURITY": {
        "en": "Maturity",
        "mr": "परिपक्वता अवस्था"
    }
}


STATUS_LABELS = {
    "active": {
        "en": "Active",
        "mr": "सक्रिय"
    },
    "completed": {
        "en": "Completed",
        "mr": "पूर्ण"
    },
    "cancelled": {
        "en": "Cancelled",
        "mr": "रद्द"
    },
    "online": {
        "en": "Online",
        "mr": "ऑनलाइन"
    },
    "offline": {
        "en": "Offline",
        "mr": "ऑफलाइन"
    },
    "ONLINE": {
        "en": "Online",
        "mr": "ऑनलाइन"
    },
    "OFFLINE": {
        "en": "Offline",
        "mr": "ऑफलाइन"
    },
    "WARNING": {
        "en": "Warning",
        "mr": "इशारा"
    },
    "NO_DATA": {
        "en": "No Data",
        "mr": "डेटा उपलब्ध नाही"
    }
}


SEVERITY_LABELS = {
    "low": {
        "en": "Low",
        "mr": "कमी"
    },
    "medium": {
        "en": "Medium",
        "mr": "मध्यम"
    },
    "high": {
        "en": "High",
        "mr": "उच्च"
    },
    "critical": {
        "en": "Critical",
        "mr": "गंभीर"
    }
}


DEVICE_TYPE_LABELS = {
    "Weather Station": {
        "en": "Weather Station",
        "mr": "हवामान केंद्र"
    },
    "Irrigation Controller": {
        "en": "Irrigation Controller",
        "mr": "सिंचन नियंत्रक"
    }
}


def _lookup(mapping, key, language):
    language = normalize_language(language)

    item = mapping.get(key)

    if not item:
        return key

    return item.get(language) or item.get("en") or key


def sensor_display_name(sensor, language="en"):
    return _lookup(
        SENSOR_LABELS,
        sensor,
        language
    )


def stage_display_name(stage, language="en"):
    return _lookup(
        STAGE_LABELS,
        stage,
        language
    )


def status_display_name(status, language="en"):
    return _lookup(
        STATUS_LABELS,
        status,
        language
    )


def severity_display_name(severity, language="en"):
    return _lookup(
        SEVERITY_LABELS,
        severity,
        language
    )


def device_type_display_name(device_type, language="en"):
    return _lookup(
        DEVICE_TYPE_LABELS,
        device_type,
        language
    )
