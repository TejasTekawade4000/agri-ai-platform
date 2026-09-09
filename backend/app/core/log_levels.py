from enum import Enum


class LogCategory(str, Enum):

    API = "API"

    PACKET = "PACKET"

    RULE_ENGINE = "RULE_ENGINE"

    DATABASE = "DATABASE"

    NOTIFICATION = "NOTIFICATION"

    DEVICE = "DEVICE"

    AUTH = "AUTH"

    SYSTEM = "SYSTEM"

    EVENT = "EVENT"

    ALERT = "ALERT"

    ADVISORY = "ADVISORY"
