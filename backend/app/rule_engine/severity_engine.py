def categorize_rules(triggered_rules):

    categorized = {

        "critical": [],
        "high": [],
        "medium": [],
        "low": []
    }

    for rule in triggered_rules:

        message = rule["message"].upper()

        if "CRITICAL" in message:

            categorized["critical"].append(rule)

        elif "HIGH" in message:

            categorized["high"].append(rule)

        elif "WARNING" in message:

            categorized["medium"].append(rule)

        else:

            categorized["low"].append(rule)

    return categorized