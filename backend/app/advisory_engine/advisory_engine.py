from app.models.advisory import Advisory
from app.models.advisory_template import AdvisoryTemplate


def get_existing_advisory(
    db,
    event_id
):

    advisory = db.query(Advisory).filter(
        Advisory.event_id == event_id
    ).first()

    return advisory


def generate_advisory(
    db,
    event
):

    existing_advisory = get_existing_advisory(
        db,
        event.id
    )

    if existing_advisory:

        return existing_advisory

    template = db.query(AdvisoryTemplate).filter(
        AdvisoryTemplate.event_type == event.event_type
    ).first()

    if not template:

        return None

    advisory = Advisory(
        event_id=event.id,
        plot_id=event.plot_id,
        advisory_type=event.event_type,
        title=template.title_template,
        message=template.message_template
    )

    db.add(advisory)

    db.commit()

    db.refresh(advisory)

    return advisory