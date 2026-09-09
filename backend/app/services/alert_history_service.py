from datetime import datetime, timedelta

from app.models.alert import Alert
from app.models.advisory import Advisory
from app.models.event import Event
from app.models.rule import Rule


def get_alert_history(
    db,
    limit=100,
    days=None,
    severity=None
):

    query = (

        db.query(
            Alert,
            Advisory,
            Event,
            Rule
        )

        .join(
            Advisory,
            Alert.advisory_id == Advisory.id
        )

        .join(
            Event,
            Advisory.event_id == Event.id
        )

        .join(
            Rule,
            Event.rule_id == Rule.id
        )
    )

    # ==========================================
    # DAYS FILTER
    # ==========================================

    if days:

        cutoff_date = (

            datetime.utcnow()

            - timedelta(days=days)
        )

        query = query.filter(
            Alert.created_at >= cutoff_date
        )

    # ==========================================
    # SEVERITY FILTER
    # ==========================================

    if severity:

        query = query.filter(
            Event.severity == severity
        )

    records = (

        query

        .order_by(
            Alert.created_at.desc()
        )

        .limit(limit)

        .all()
    )

    history = []

    for alert, advisory, event, rule in records:

        history.append({

            "alert_id": alert.id,

            "rule_id": rule.id,

            "rule_code": rule.rule_code,

            "rule_name": rule.name,

            "severity": event.severity,

            "message": advisory.message,

            "event_time": event.created_at,

            "alert_time": alert.created_at
        })

    return history