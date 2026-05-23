from datetime import date

from app.models.crop_stage_template import CropStageTemplate


def calculate_crop_day(sowing_date):

    today = date.today()

    delta = today - sowing_date

    return delta.days


def resolve_crop_stage(db, crop_id, current_day):

    stages = db.query(CropStageTemplate).filter(
        CropStageTemplate.crop_id == crop_id
    ).all()

    for stage in stages:

        if stage.start_day <= current_day <= stage.end_day:

            return stage.stage_name

    return "Unknown"