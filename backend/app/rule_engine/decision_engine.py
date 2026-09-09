# =========================================================
# SPRAY DECISION PRIORITY
# =========================================================

SPRAY_PRIORITY = {

    "CRITICAL BLOCKED": 5,

    "BLOCKED": 4,

    "RESTRICTED": 3,

    "LIMITED": 2,

    "ALLOWED": 1
}


# =========================================================
# EXTRACT STATUS
# =========================================================

def extract_spray_status(
    message
):

    if not message:
        return None

    message = message.upper()

    if "CRITICAL BLOCKED" in message:
        return "CRITICAL BLOCKED"

    if "BLOCKED" in message:
        return "BLOCKED"

    if "RESTRICTED" in message:
        return "RESTRICTED"

    if "LIMITED" in message:
        return "LIMITED"

    if "ALLOWED" in message:
        return "ALLOWED"

    return None


# =========================================================
# FINAL DECISION FROM NEWLY TRIGGERED RULES
# =========================================================

def build_final_decision(
    triggered_rules
):

    spray_rules = []

    for rule in triggered_rules:

        if rule["action_type"] != "spray_status":
            continue

        status = extract_spray_status(
            rule["message"]
        )

        if not status:
            continue

        spray_rules.append({

            "status": status,

            "priority":
                SPRAY_PRIORITY[status],

            "rule":
                rule
        })

    # ==========================================
    # NO SPRAY RULES
    # ==========================================

    if not spray_rules:
        return {}

    # ==========================================
    # HIGHEST PRIORITY WINS
    # ==========================================

    final_rule = max(
        spray_rules,
        key=lambda x: x["priority"]
    )

    return {

        "spray_status":
            final_rule["status"],

        "reason_rule":
            final_rule["rule"]["rule_code"],

        "message":
            final_rule["rule"]["message"]
    }


# =========================================================
# FINAL DECISION FROM CURRENTLY ACTIVE RULES
# =========================================================

def build_active_final_decision(
    active_rules
):

    spray_rules = []

    for rule in active_rules:

        if rule["action_type"] != "spray_status":
            continue

        status = extract_spray_status(
            rule["message"]
        )

        if not status:
            continue

        spray_rules.append({

            "status":
                status,

            "priority":
                SPRAY_PRIORITY[status],

            "rule":
                rule
        })

    # ==========================================
    # NO ACTIVE SPRAY RULE
    # ==========================================

    if not spray_rules:
        return {}

    # ==========================================
    # HIGHEST PRIORITY WINS
    # ==========================================

    final_rule = max(
        spray_rules,
        key=lambda x: x["priority"]
    )

    return {

        "spray_status":
            final_rule["status"],

        "reason_rule":
            final_rule["rule"]["rule_code"],

        "message":
            final_rule["rule"]["message"]
    }
