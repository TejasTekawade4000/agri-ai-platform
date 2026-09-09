# app/services/decision_service.py

from app.core.config import (
    IS_DEVELOPMENT
)

from app.core.app_logger import app_logger

from app.rule_engine.context_engine import (
    build_sensor_context
)

from app.rule_engine.history_context import (
    enrich_history_context
)

from app.rule_engine.temporal_engine import (
    enrich_temporal_context
)

from app.rule_engine.device_health import (
    check_device_health
)

from app.rule_engine.validator import (
    validate_context
)

from app.rule_engine.sensor_quality_engine import (
    check_sensor_quality
)

from app.rule_engine.evaluator import (
    run_rule_engine
)

from app.rule_engine.conflict_resolver import (
    resolve_conflicts
)

from app.rule_engine.severity_engine import (
    categorize_rules
)

from app.rule_engine.action_aggregator import (
    build_farmer_actions
)

from app.models.active_rule_state import (
    ActiveRuleState
)

from app.models.rule import (
    Rule
)

from app.models.rule_action import (
    RuleAction
)

from app.rule_engine.decision_engine import (
    build_final_decision,
    build_active_final_decision
)

def get_current_active_rules(
    db,
    plot_id
):

    rows = (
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
            ActiveRuleState.plot_id == plot_id,
            Rule.is_active == True
        )
        .all()
    )

    active_rules = []

    severity_map = {

        1: "low",

        2: "medium",

        3: "high",

        4: "critical"
    }

    for state, rule, action in rows:

        active_rules.append({

            "rule_id":
                rule.id,

            "rule_code":
                rule.rule_code,

            "rule_name":
                rule.name,

            "severity":
                severity_map.get(
                    rule.severity_id,
                    "unknown"
                ),

            "action_type":
                action.action_type,

            "message":
                action.action_message,

            "activated_at":
                state.activated_at
        })

    return active_rules

def get_decision_payload(

    db,

    device_id=1,

    enable_dev_overrides=False

):

    app_logger.info(

        "RULE_ENGINE",

        "DECISION_STARTED",

        f"Building decision payload | Device={device_id}"

    )

    # ==========================================
    # CONTEXT
    # ==========================================

    context = build_sensor_context(

        db=db,

        device_id=device_id

    )

    context = enrich_history_context(
        db,
        context
    )

    context = enrich_temporal_context(
        context
    )

    app_logger.info(

        "RULE_ENGINE",

        "CONTEXT_READY",

        f"Plot={context.get('plot_id')} "
        f"Stage={context.get('current_stage')} "
        f"Crop={context.get('crop')}"

    )

    # ==========================================
    # DEVICE HEALTH
    # ==========================================

    device_health = check_device_health(
        context
    )

    app_logger.info(

        "RULE_ENGINE",

        "DEVICE_HEALTH",

        f"Issues={len(device_health)}"

    )

    development_warning = None

    if (

        IS_DEVELOPMENT

        and

        len(device_health) > 0

    ):

        development_warning = (
            "Running using stale sensor data"
        )

    # ==========================================
    # VALIDATION
    # ==========================================

    context, validation_errors = validate_context(
        context
    )

    app_logger.info(

        "RULE_ENGINE",

        "VALIDATION",

        f"Validation Errors={len(validation_errors)}"

    )

    # ==========================================
    # SENSOR QUALITY
    # ==========================================

    sensor_quality = check_sensor_quality(

        db,

        context

    )

    app_logger.info(

        "RULE_ENGINE",

        "SENSOR_QUALITY",

        f"Status={sensor_quality['status']}"

    )

    # ==========================================
    # DEVELOPMENT OVERRIDES
    # ==========================================

    if enable_dev_overrides:

        context["current_stage"] = "Germination"

        context["current_day"] = 20

        context["dead_hearts"] = True

        context["germination_count"] = 80

        context["light_intensity"] = 15000

        context["low_light_days"] = 3

        context["crawler_hoppers"] = False

        context["stalk_borer_damage"] = False

    # ==========================================
    # RULE ENGINE
    # ==========================================

    results = run_rule_engine(

        db,

        context

    )

    app_logger.rule_engine_started(
        device_id
    )

    # ==========================================
    # CONFLICT RESOLUTION
    # ==========================================

    results = resolve_conflicts(
        results
    )

    app_logger.info(

        "RULE_ENGINE",

        "CONFLICT_RESOLUTION",

        f"Remaining Rules={len(results)}"

    )

    # ==========================================
    # SEVERITY VIEW
    # ==========================================

    severity_view = categorize_rules(
        results
    )

    app_logger.info(

        "RULE_ENGINE",

        "SEVERITY_SUMMARY",

        f"Critical={len(severity_view['critical'])}, "
        f"High={len(severity_view['high'])}, "
        f"Medium={len(severity_view['medium'])}, "
        f"Low={len(severity_view['low'])}"

    )

    # ==========================================
    # CURRENT ACTIVE RULES
    # ==========================================

    active_rules = get_current_active_rules(
        db,
        context.get("plot_id")
    )

    app_logger.info(

        "RULE_ENGINE",

        "ACTIVE_RULES",

        f"Currently Active Rules={len(active_rules)}"

    )

    # ==========================================
    # FARMER ACTIONS
    # ==========================================

    farmer_actions = build_farmer_actions(
        active_rules
    )

    total_actions = (

        len(farmer_actions["critical"])

        +

        len(farmer_actions["high"])

        +

        len(farmer_actions["medium"])

        +

        len(farmer_actions["low"])

    )

    app_logger.info(

        "RULE_ENGINE",

        "FARMER_ACTIONS",

        f"Actions Generated={total_actions}"

    )

    # ==========================================
    # FINAL DECISION
    # ==========================================

    final_decision = build_active_final_decision(
        active_rules
    )

    app_logger.info(

        "RULE_ENGINE",

        "DECISION_COMPLETED",

        f"Triggered Rules={len(results)}"

    )

    app_logger.info(

        "RULE_ENGINE",

        "DECISION_PAYLOAD_READY",

        "Returning decision payload"

    )

    return {

        "context":
            context,

        "device_health":
            device_health,

        "sensor_quality":
            sensor_quality,

        "validation_errors":
            validation_errors,

        "development_warning":
            development_warning,

        "final_decision":
            final_decision,

        "farmer_actions":
            farmer_actions,

        "rule_summary":
            severity_view,

        "triggered_rules":
            results

    }
