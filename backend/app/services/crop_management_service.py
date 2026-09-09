from datetime import (
    datetime,
    timezone
)

from sqlalchemy import func

from app.models.crop import Crop
from app.models.crop_cycle import CropCycle

from app.lifecycle.lifecycle_service import (
    get_crop_lifecycle
)


def normalize_crop_name(
    crop_name
):

    return " ".join(
        crop_name
        .strip()
        .split()
    )


def get_or_create_crop(
    db,
    crop_name
):

    normalized = normalize_crop_name(
        crop_name
    )

    crop = (
        db.query(Crop)
        .filter(
            func.lower(
                func.trim(
                    Crop.name
                )
            )
            ==
            normalized.lower()
        )
        .first()
    )

    if crop:

        return (
            crop,
            False
        )

    # Preserve readable display name.
    display_name = normalized.title()

    crop = Crop(
        name=display_name
    )

    db.add(
        crop
    )

    db.flush()

    return (
        crop,
        True
    )


def get_active_crop_cycle(
    db,
    plot_id
):

    return (
        db.query(CropCycle)
        .filter(
            CropCycle.plot_id
            == plot_id,

            CropCycle.status
            == "active"
        )
        .first()
    )


def create_crop_cycle(
    db,
    plot_id,
    crop_name,
    sowing_date,
    expected_harvest_date
):

    if (
        expected_harvest_date
        <= sowing_date
    ):

        raise ValueError(
            "Expected harvest date must be "
            "after sowing date"
        )

    active_cycle = (
        get_active_crop_cycle(
            db=db,
            plot_id=plot_id
        )
    )

    if active_cycle:

        raise RuntimeError(
            "Plot already has an active crop cycle"
        )

    crop, newly_created = (
        get_or_create_crop(
            db=db,
            crop_name=crop_name
        )
    )

    cycle = CropCycle(

        plot_id=
            plot_id,

        crop_id=
            crop.id,

        sowing_date=
            sowing_date,

        expected_harvest_date=
            expected_harvest_date,

        status=
            "active"
    )

    db.add(
        cycle
    )

    db.flush()

    return (
        cycle,
        crop,
        newly_created
    )


def cancel_crop_cycle(
    db,
    cycle,
    farmer_id,
    reason
):

    cycle.status = "cancelled"

    cycle.ended_at = (
        datetime.now(
            timezone.utc
        )
    )

    cycle.end_reason = (
        reason
        or
        "FARMER_REQUEST"
    )

    cycle.cancelled_by = (
        farmer_id
    )

    db.flush()
