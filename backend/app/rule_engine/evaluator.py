from multiprocessing import context
from unittest import result
from app.notification_engine.alert_engine import create_alert
from app.services.notification_policy import (
    should_surface_rule,
    advisory_cooldown,
    recently_surfaced_rule,
)
from app.models.rule import Rule
from app.models.rule_condition import (
    RuleCondition
)

from datetime import datetime
from app.core.app_logger import app_logger

from app.services.rule_audit_service import (
    log_rule_execution
)

from app.rule_engine.history_engine import (
    check_duration_above,
    check_duration_below
)

from app.rule_engine.explainability_engine import (
    build_trigger_reason
)

from app.models.active_rule_state import (
    ActiveRuleState
)

from app.models.rule_action import (
    RuleAction
)

from app.models.event import Event

from app.models.advisory import Advisory

from app.models.alert import Alert
#from backend.app.services.rule_audit_service import log_rule_execution


# =========================================================
# SINGLE CONDITION CHECKER
# =========================================================

def evaluate_condition(
    sensor_value,
    operator,
    threshold_value=None,
    value_1=None,
    value_2=None
):

    if sensor_value is None:
        return False

    # ==========================================
    # BETWEEN
    # ==========================================

    if operator == "between":

        return (
            sensor_value >= value_1
            and
            sensor_value <= value_2
        )

    # ==========================================
    # GREATER THAN
    # ==========================================

    elif operator == ">":

        return sensor_value > threshold_value

    elif operator == ">=":

        return sensor_value >= threshold_value

    # ==========================================
    # LESS THAN
    # ==========================================

    elif operator == "<":

        return sensor_value < threshold_value

    elif operator == "<=":

        return sensor_value <= threshold_value

    # ==========================================
    # EQUAL
    # ==========================================

    elif operator == "==":

        return sensor_value == threshold_value

    # ==========================================
    # NOT EQUAL
    # ==========================================

    elif operator == "!=":

        return sensor_value != threshold_value

    # ==========================================
    # HISTORY AVERAGE
    # ==========================================

    elif operator == "AVERAGE_ABOVE":

        return sensor_value > threshold_value

    elif operator == "AVERAGE_BELOW":

        return sensor_value < threshold_value
    return False


# =========================================================
# MAIN RULE ENGINE
# =========================================================


def rule_allowed_for_source(rule, context):
    source = context.get("source_type")
    code = (getattr(rule, "rule_code", None) or "").upper()

    controller_rule = (
        code.startswith("SOIL-")
        or code == "STG2-ADV-02"
    )

    if source == "irrigation_controller":
        return controller_rule

    if source == "weather_station":
        return not (
            controller_rule
            or code.startswith("WATER-")
        )

    return True


def run_rule_engine(
    db,
    context
):

    triggered_actions = []

    app_logger.rule_engine_started(

        context["device_id"]

    )

    # ==========================================
    # RUNTIME DEDUPLICATION
    # ==========================================

    seen_rules = set()


    currently_active_rule_ids = set()
    evaluated_rule_ids = set()
    # ==========================================
    # LOAD RULES
    # ==========================================

    rules = db.query(
        Rule
    ).filter(
        Rule.is_active == True
    ).all()

    app_logger.info(

        "RULE_ENGINE",

        "RULES_LOADED",

        f"Loaded {len(rules)} active rules"

    )

    current_stage = context.get(
        "current_stage"
    )

    current_day = context.get(
        "current_day"
    )

    current_crop_id = context.get(
        "crop_id"
    )

    # ==========================================
    # RULE LOOP
    # ==========================================

    for rule in rules:

        # SOURCE-AWARE RULE FILTER
        if not rule_allowed_for_source(rule, context):
            continue
        evaluated_rule_ids.add(rule.id)
        app_logger.info(

            "RULE_ENGINE",

            "RULE_EVALUATING",

            rule.rule_code

        )
        # ======================================
        # CROP FILTERING
        # ======================================

        if rule.crop_id is not None:

            if current_crop_id != rule.crop_id:

                continue

        # ======================================
        # STAGE FILTERING
        # ======================================

        if rule.applicable_stage:

            current_stage_normalized = (
                str(current_stage)
                .strip()
                .upper()
            )

            applicable_stage_normalized = (
                str(rule.applicable_stage)
                .strip()
                .upper()
            )

            if (
                current_stage_normalized
                !=
                applicable_stage_normalized
            ):

                continue

        # =====================================
        # NIGHT RULE FILTER
        # =====================================

        if rule.rule_code.startswith(
            "NIGHT-"
        ):

             if not context.get(
                "is_night",
                False
            ):

                continue


        # ======================================
        # DAY FILTERING
        # ======================================

        if rule.min_day is not None:

            if current_day < rule.min_day:

                continue

        if rule.max_day is not None:

            if current_day > rule.max_day:

                continue

        # ======================================
        # LOAD CONDITIONS
        # ======================================

        conditions = db.query(
            RuleCondition
        ).filter(
            RuleCondition.rule_id == rule.id
        ).all()

        if not conditions:

            continue

        # ======================================
        # EVALUATE CONDITIONS
        # ======================================

        condition_results = []

        trigger_reasons = []

        for condition in conditions:

            # ======================================
            # DURATION RULES
            # ======================================

            if condition.operator == "DURATION_ABOVE":

                result = check_duration_above(
                    db=db,
                    device_id=context["device_id"],
                    parameter_name=condition.parameter_name,
                    threshold=condition.threshold_value,
                    hours=condition.duration_hours
                )

                # Duration conditions must participate
                # in the final all(condition_results) decision.
                condition_results.append(result)

                if result:

                    trigger_reasons.append({

                        "parameter": condition.parameter_name,

                        "operator": "DURATION_ABOVE",

                        "threshold": condition.threshold_value,

                        "duration_hours": condition.duration_hours
                    })

            elif condition.operator == "DURATION_BELOW":

                result = check_duration_below(
                    db=db,
                    device_id=context["device_id"],
                    parameter_name=condition.parameter_name,
                    threshold=condition.threshold_value,
                    hours=condition.duration_hours
                )

                # Duration conditions must participate
                # in the final all(condition_results) decision.
                condition_results.append(result)

                if result:

                    trigger_reasons.append({

                        "parameter": condition.parameter_name,

                        "operator": "DURATION_BELOW",

                        "threshold": condition.threshold_value,

                        "duration_hours": condition.duration_hours
                    })

            # ======================================
            # NORMAL RULES
            # ======================================

            else:

                sensor_value = context.get(
                    condition.parameter_name
                )

                result = evaluate_condition(

                    sensor_value=sensor_value,

                    operator=condition.operator,

                    threshold_value=condition.threshold_value,

                    value_1=condition.value_1,

                    value_2=condition.value_2
                )

                condition_results.append(result)

                if result:

                    trigger_reasons.append(

                        build_trigger_reason(

                            condition,

                            sensor_value
                        )
                    )
        

        # ======================================
        # FINAL RULE DECISION
        # ======================================

        if all(condition_results):

            currently_active_rule_ids.add(
                rule.id
            )

            # ==================================
            # CHECK ACTIVE STATE
            # ==================================

            active_state = db.query(
                ActiveRuleState
            ).filter(
                ActiveRuleState.rule_id == rule.id,
                ActiveRuleState.plot_id == context.get("plot_id")
            ).first()

            # Rule already active -> don't create new event
            if active_state:
                app_logger.rule_duplicate(

                    rule.rule_code
                )

                continue

            # ==================================
            # CREATE ACTIVE STATE
            # ==================================
            app_logger.rule_triggered(

                rule.rule_code
            )

            new_state = ActiveRuleState(

                rule_id=rule.id,

                

                  plot_id=context.get("plot_id"),
is_active=True
            )

            db.add(new_state)

            app_logger.active_rule_created(

                rule.rule_code
            )

            db.commit()

            log_rule_execution(

                db=db,

                device_id=context["device_id"],

                rule=rule,

                severity=str(rule.severity_id),

                trigger_reasons=trigger_reasons
            )

            app_logger.audit_logged(

                rule.rule_code
            )

            actions = db.query(
                RuleAction
            ).filter(
                RuleAction.rule_id == rule.id
            ).all()

            for action in actions:

                unique_key = (

                    rule.rule_code,

                    action.action_type,

                    action.action_message
                )

                if unique_key in seen_rules:

                    continue

                seen_rules.add(unique_key)

                # ==================================
                # CREATE EVENT
                # ==================================
                severity_map = {

                    1: "low",
                    2: "medium",
                    3: "high",
                    4: "critical"
                }

                # ==================================
                # DEFENSIVE ACTIVE EVENT CHECK
                # ==================================

                existing_event = (
                    db.query(Event)
                    .filter(
                        Event.rule_id == rule.id,
                        Event.plot_id == context.get("plot_id"),
                        Event.status == "active"
                    )
                    .order_by(
                        Event.created_at.desc()
                    )
                    .first()
                )

                if existing_event:

                    app_logger.rule_duplicate(
                        rule.rule_code
                    )

                    continue

                event = Event(
                    rule_id=rule.id,
                    plot_id=context.get("plot_id"),
                    severity=severity_map.get(
                        rule.severity_id,
                        "unknown"
                    ),
                    created_at=datetime.utcnow(),
                    status="active"
                )

                db.add(event)

                db.flush()

                db.refresh(event)

                app_logger.event_created(

                    event.id,

                    rule.rule_code
                )

                # ==================================
                # FARMER-FACING NOTIFICATION POLICY
                # ==================================

                surface_advisory, policy_reason = should_surface_rule(
                    rule.rule_code,
                    event.severity
                )

                if (
                    surface_advisory
                    and policy_reason != "critical_immediate"
                ):
                    cooldown = advisory_cooldown(
                        rule.rule_code
                    )

                    if recently_surfaced_rule(
                        db=db,
                        advisory_model=Advisory,
                        event_model=Event,
                        rule_id=rule.id,
                        plot_id=context.get("plot_id"),
                        cooldown=cooldown,
                    ):
                        surface_advisory = False
                        policy_reason = "cooldown"

                advisory = None
                alert = None

                if surface_advisory:

                    # ==================================
                    # CREATE ADVISORY
                    # ==================================

                    advisory = Advisory(
                        event_id=event.id,
                        plot_id=context.get("plot_id"),
                        advisory_type=action.action_type,
                        title=rule.name,
                        message=action.action_message
                    )

                    db.add(advisory)
                    db.flush()
                    db.refresh(advisory)

                    app_logger.advisory_created(
                        advisory.id,
                        rule.rule_code
                    )

                    # ==================================
                    # CREATE ALERT
                    # ==================================

                    alert = create_alert(
                        db=db,
                        farmer_id=context.get("farmer_id"),
                        advisory=advisory
                    )

                    app_logger.alert_created(
                        alert.id,
                        rule.rule_code
                    )

                else:
                    print(
                        "[NOTIFICATION_POLICY] "
                        f"Farmer advisory suppressed | "
                        f"rule={rule.rule_code} "
                        f"reason={policy_reason}"
                    )

                triggered_actions.append({

                    "rule_id": rule.id,

                    "rule_code": rule.rule_code,

                    "rule_name": rule.name,

                    "stage": rule.applicable_stage,

                    "event_id": event.id,

                    "advisory_id": advisory.id if advisory else None,

                    "alert_id": alert.id if alert else None,

                    "trigger_reasons": trigger_reasons,

                    "action_type": action.action_type,

                    "message": action.action_message
                })                      

    # ==========================================
    # CLEAR / RESOLVE RULE STATES
    # ==========================================

    current_plot_id = context.get(
        "plot_id"
    )

    active_states = db.query(
          ActiveRuleState
      ).filter(
          ActiveRuleState.plot_id == current_plot_id
      ).all()

    for state in active_states:

        if (
            state.rule_id in evaluated_rule_ids
            and state.rule_id not in currently_active_rule_ids
        ):

            app_logger.active_rule_removed(
                str(state.rule_id)
            )

            # ======================================
            # RESOLVE ACTIVE EVENTS
            # ======================================

            active_events = (
                db.query(Event)
                .filter(
                    Event.rule_id == state.rule_id,
                    Event.plot_id == current_plot_id,
                    Event.status == "active"
                )
                .all()
            )

            for event in active_events:

                event.status = "resolved"

                # ==================================
                # RESOLVE ASSOCIATED ADVISORIES
                # ==================================

                (
                    db.query(Advisory)
                    .filter(
                        Advisory.event_id == event.id,
                        Advisory.status == "active"
                    )
                    .update(
                        {
                            Advisory.status:
                                "resolved"
                        },
                        synchronize_session=False
                    )
                )

            # ======================================
            # REMOVE ACTIVE SUPPRESSION STATE
            # ======================================

            db.delete(state)

    db.commit()

    app_logger.db_commit()


    app_logger.rule_engine_completed(

        len(triggered_actions)

    )
    return triggered_actions
