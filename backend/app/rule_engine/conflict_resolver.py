SPRAY_PRIORITY = {

    "BLOCKED": 100,

    "RESTRICTED": 80,

    "WARNING": 50,

    "ALLOWED": 10
}


def resolve_conflicts(triggered_rules):

    spray_rules = []

    other_rules = []

    for rule in triggered_rules:

        if rule["action_type"] == "spray_status":

            spray_rules.append(rule)

        else:

            other_rules.append(rule)

    if spray_rules:

        winner = None

        highest = -1

        for rule in spray_rules:

            message = rule["message"].upper()

            if "BLOCKED" in message:

                score = 100

            elif "RESTRICTED" in message:

                score = 80

            elif "WARNING" in message:

                score = 50

            else:

                score = 10

            if score > highest:

                highest = score

                winner = rule

        other_rules.append(winner)

    return other_rules