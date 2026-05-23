from datetime import datetime, timedelta

from app.models.event import Event


def get_existing_event(
    db,
    plot_id,
    event_type
):

    thirty_minutes_ago = datetime.utcnow() - timedelta(minutes=30)

    existing_event = db.query(Event).filter(
        Event.plot_id == plot_id,
        Event.event_type == event_type,
        Event.created_at >= thirty_minutes_ago
    ).first()

    return existing_event


def create_event(
    db,
    rule_id,
    plot_id,
    severity,
    event_type,
    message
):

    existing_event = get_existing_event(
        db,
        plot_id,
        event_type
    )

    if existing_event:

        return existing_event

    event = Event(
        rule_id=rule_id,
        plot_id=plot_id,
        severity=severity,
        event_type=event_type,
        message=message
    )

    db.add(event)

    db.commit()

    db.refresh(event)

    return event