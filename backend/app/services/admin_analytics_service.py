from sqlalchemy import func
from sqlalchemy.sql import cast
from sqlalchemy import Date
from app.models.alert import Alert
from app.models.advisory import Advisory
from app.models.event import Event
from app.models.rule import Rule


def get_alert_analytics(db):

    total_alerts = db.query(
        Alert
    ).count()

    critical_alerts = db.query(
        Event
    ).filter(
        Event.severity == "critical"
    ).count()

    high_alerts = db.query(
        Event
    ).filter(
        Event.severity == "high"
    ).count()

    medium_alerts = db.query(
        Event
    ).filter(
        Event.severity == "medium"
    ).count()

    low_alerts = db.query(
        Event
    ).filter(
        Event.severity == "low"
    ).count()

    top_rules_query = (

        db.query(

            Rule.rule_code,

            func.count(
                Event.id
            ).label("count")

        )

        .join(
            Event,
            Event.rule_id == Rule.id
        )

        .group_by(
            Rule.rule_code
        )

        .order_by(
            func.count(
                Event.id
            ).desc()
        )

        .limit(10)

        .all()
    )

    top_rules = []

    for rule_code, count in top_rules_query:

        top_rules.append({

            "rule_code": rule_code,

            "count": count
        })

    return {

        "total_alerts": total_alerts,

        "critical_alerts": critical_alerts,

        "high_alerts": high_alerts,

        "medium_alerts": medium_alerts,

        "low_alerts": low_alerts,

        "top_rules": top_rules
    }

def get_alert_trends(db):

    rows = (

        db.query(

            cast(
                Event.created_at,
                Date
            ).label("event_date"),

            func.count(
                Event.id
            ).label("count")

        )

        .group_by(
            cast(
                Event.created_at,
                Date
            )
        )

        .order_by(
            cast(
                Event.created_at,
                Date
            )
        )

        .all()
    )

    result = []

    for event_date, count in rows:

        result.append({

            "date": str(event_date),

            "count": count
        })

    return result