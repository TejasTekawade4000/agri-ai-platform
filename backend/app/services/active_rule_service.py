from app.models.active_rule_state import ActiveRuleState
from app.models.rule import Rule
from app.models.rule_action import RuleAction


def get_active_rule_actions(db, device_id=None, farmer_id=None):

    query = (
        db.query(
            ActiveRuleState,
            Rule,
            RuleAction
        )
        .join(
            Rule,
            Rule.id == ActiveRuleState.rule_id
        )
        .join(
            RuleAction,
            RuleAction.rule_id == Rule.id
        )
        .filter(
            ActiveRuleState.is_active == True,
            Rule.is_active == True
        )
    )

    results = query.all()

    return results
