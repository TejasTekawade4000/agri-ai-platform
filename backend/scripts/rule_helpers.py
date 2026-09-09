from app.models.rule import Rule

from app.models.rule_condition import (
    RuleCondition
)

from app.models.rule_action import (
    RuleAction
)

from app.models.rule_category import (
    RuleCategory
)

from app.models.severity_level import (
    SeverityLevel
)


# =====================================================
# CATEGORY LOOKUP
# =====================================================

def get_category_id(
    db,
    category_name
):

    category = db.query(
        RuleCategory
    ).filter(
        RuleCategory.name == category_name
    ).first()

    if not category:

        raise Exception(
            f"Category not found: {category_name}"
        )

    return category.id


# =====================================================
# SEVERITY LOOKUP
# =====================================================

def get_severity_id(
    db,
    severity_name
):

    severity = db.query(
        SeverityLevel
    ).filter(
        SeverityLevel.level == severity_name
    ).first()

    if not severity:

        raise Exception(
            f"Severity not found: {severity_name}"
        )

    return severity.id


# =====================================================
# CREATE RULE
# =====================================================

def create_rule(

    db,

    name,

    rule_code,

    description,

    category_name,

    severity_name,

    applicable_stage=None,

    min_day=None,

    max_day=None
):

    # =================================================
    # CATEGORY
    # =================================================

    category_id = get_category_id(
        db,
        category_name
    )

    # =================================================
    # SEVERITY
    # =================================================

    severity_id = get_severity_id(
        db,
        severity_name
    )

    # =================================================
    # EXISTING RULE CHECK
    # =================================================

    existing = db.query(
        Rule
    ).filter(
        Rule.rule_code == rule_code
    ).first()

    if existing:

        return existing

    # =================================================
    # CREATE RULE
    # =================================================

    rule = Rule(

        name=name,

        rule_code=rule_code,

        description=description,

        category_id=category_id,

        severity_id=severity_id,

        applicable_stage=applicable_stage,

        min_day=min_day,

        max_day=max_day,

        is_active=True
    )

    db.add(rule)

    db.commit()

    db.refresh(rule)

    return rule


# =====================================================
# CREATE CONDITION
# =====================================================

def create_condition(

    db,

    rule_id,

    parameter_name,

    operator,

    threshold_value=None,

    text_value=None,

    value_1=None,

    value_2=None,

    duration_hours=None,

    condition_group="AND"
):

    existing = db.query(
        RuleCondition
    ).filter(

        RuleCondition.rule_id == rule_id,

        RuleCondition.parameter_name == parameter_name,

        RuleCondition.operator == operator,

        RuleCondition.threshold_value == threshold_value,

        RuleCondition.text_value == text_value

    ).first()

    if existing:

        return existing

    condition = RuleCondition(

        rule_id=rule_id,

        parameter_name=parameter_name,

        operator=operator,

        threshold_value=threshold_value,

        text_value=text_value,

        value_1=value_1,

        value_2=value_2,

        duration_hours=duration_hours,

        condition_group=condition_group
    )

    db.add(condition)

    db.commit()

    db.refresh(condition)

    return condition


# =====================================================
# CREATE ACTION
# =====================================================

def create_action(

    db,

    rule_id,

    action_type,

    action_message
):

    existing = db.query(
        RuleAction
    ).filter(

        RuleAction.rule_id == rule_id,

        RuleAction.action_type == action_type,

        RuleAction.action_message == action_message

    ).first()

    if existing:

        return existing

    action = RuleAction(

        rule_id=rule_id,

        action_type=action_type,

        action_message=action_message
    )

    db.add(action)

    db.commit()

    db.refresh(action)

    return action