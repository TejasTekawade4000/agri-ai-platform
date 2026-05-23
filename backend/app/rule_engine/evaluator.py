from app.models.rule import Rule
from app.models.rule_condition import RuleCondition
from app.models.rule_action import RuleAction

from app.rule_engine.event_engine import create_event

from app.advisory_engine.advisory_engine import generate_advisory

from app.notification_engine.alert_engine import create_alert


def evaluate_rule(context, condition):

    parameter_value = context.get(condition.parameter_name)

    if parameter_value is None:
        return False

    if condition.operator == ">":
        return parameter_value > condition.threshold_value

    if condition.operator == "<":
        return parameter_value < condition.threshold_value

    if condition.operator == ">=":
        return parameter_value >= condition.threshold_value

    if condition.operator == "<=":
        return parameter_value <= condition.threshold_value

    if condition.operator == "==":
        return parameter_value == condition.threshold_value

    return False


def run_rule_engine(db, context):

    triggered_actions = []

    rules = db.query(Rule).filter(
        Rule.is_active == True
    ).all()

    for rule in rules:

        conditions = db.query(RuleCondition).filter(
            RuleCondition.rule_id == rule.id
        ).all()

        all_conditions_passed = True

        for condition in conditions:

            result = evaluate_rule(context, condition)

            if not result:
                all_conditions_passed = False
                break

        if all_conditions_passed:

            # CREATE / REUSE EVENT

            event = create_event(
                db=db,
                rule_id=rule.id,
                plot_id=1,
                severity="critical",
                event_type="disease_risk",
                message=rule.description
            )

            # CREATE / REUSE ADVISORY

            advisory = generate_advisory(
                db=db,
                event=event
            )

            # CREATE ALERT ONLY IF ADVISORY EXISTS

            alert = None

            if advisory:

                alert = create_alert(
                    db=db,
                    farmer_id=1,
                    advisory=advisory
                )

            actions = db.query(RuleAction).filter(
                RuleAction.rule_id == rule.id
            ).all()

            for action in actions:

                triggered_actions.append({
                    "event_id": event.id,
                    "advisory_id": advisory.id if advisory else None,
                    "alert_id": alert.id if alert else None,
                    "rule_name": rule.name,
                    "action_type": action.action_type,
                    "message": action.action_message
                })

    return triggered_actions