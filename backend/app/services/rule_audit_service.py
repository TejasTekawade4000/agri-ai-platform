import json

from app.models.rule_execution_log import (
    RuleExecutionLog
)


def log_rule_execution(

    db,

    device_id,

    rule,

    severity,

    trigger_reasons

):

    log = RuleExecutionLog(

        device_id=device_id,

        rule_id=rule.id,

        rule_code=rule.rule_code,

        rule_name=rule.name,

        severity=severity,

        triggered=True,

        trigger_reason=json.dumps(
            trigger_reasons
        )
    )

    db.add(log)

    db.commit()

    db.refresh(log)

    return log