def build_farmer_actions(
    active_rules
):

    actions = {
        "critical": [],
        "high": [],
        "medium": [],
        "low": []
    }

    for rule in active_rules:

        severity = rule.get(
            "severity",
            "low"
        )

        action = {
            "rule_id": rule.get("rule_id"),
            "rule_code": rule.get("rule_code"),
            "rule_name": rule.get("rule_name"),
            "action_type": rule.get("action_type"),
            "message": rule.get("message"),
            "activated_at": rule.get("activated_at")
        }

        if severity not in actions:
            severity = "low"

        actions[severity].append(action)

    return actions
