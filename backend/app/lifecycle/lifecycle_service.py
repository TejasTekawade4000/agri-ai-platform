from datetime import date

from app.models.crop_stage_template import (
    CropStageTemplate
)


# ============================================================
# CALCULATE CURRENT CROP DAY
# ============================================================

def calculate_crop_day(
    sowing_date,
    today=None
):

    if sowing_date is None:
        return None

    if today is None:
        today = date.today()

    return max(
        (
            today
            - sowing_date
        ).days,
        0
    )


# ============================================================
# RESOLVE CURRENT CROP STAGE
# ============================================================

def resolve_crop_stage(
    db,
    crop_id,
    current_day
):

    if crop_id is None:
        return "UNKNOWN"

    if current_day is None:
        return "UNKNOWN"

    stages = (
        db.query(
            CropStageTemplate
        )
        .filter(
            CropStageTemplate.crop_id
            == crop_id
        )
        .order_by(
            CropStageTemplate.start_day
        )
        .all()
    )

    for stage in stages:

        if (
            stage.start_day is None
            or
            stage.end_day is None
        ):
            continue

        if (
            stage.start_day
            <= current_day
            <= stage.end_day
        ):

            return (
                stage.stage_name
                .strip()
                .upper()
            )

    return "UNKNOWN"


# ============================================================
# BUILD CURRENT LIFECYCLE
# ============================================================

def get_crop_lifecycle(
    db,
    crop_cycle
):

    if crop_cycle is None:

        return {
            "current_day": None,
            "current_stage": "UNKNOWN"
        }

    current_day = calculate_crop_day(
        crop_cycle.sowing_date
    )

    current_stage = resolve_crop_stage(
        db=db,
        crop_id=crop_cycle.crop_id,
        current_day=current_day
    )

    return {

        "crop_cycle_id":
            crop_cycle.id,

        "crop_id":
            crop_cycle.crop_id,

        "sowing_date":
            crop_cycle.sowing_date,

        "expected_harvest_date":
            crop_cycle.expected_harvest_date,

        "current_day":
            current_day,

        "current_stage":
            current_stage
    }
