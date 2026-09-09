from datetime import datetime

from app.models.event import Event


def create_event(

    db,

    rule_id,

    plot_id,

    severity,

    event_type,

    message
):

    # =================================================
    # CHECK EXISTING ACTIVE EVENT
    # SAME RULE + SAME PLOT
    # =================================================

    existing_event = db.query(
        Event
    ).filter(

        Event.rule_id == rule_id,

        Event.plot_id == plot_id,

        Event.status == "active"

    ).first()

    # =================================================
    # REUSE SAME RULE EVENT
    # =================================================

    if existing_event:

        return existing_event

    # =================================================
    # CREATE NEW EVENT
    # =================================================

    event = Event(

        rule_id=rule_id,

        plot_id=plot_id,

        severity=severity,

        event_type=event_type,

        message=message,

        status="active",

        created_at=datetime.utcnow()
    )

    db.add(event)

    db.commit()

    db.refresh(event)

    return event