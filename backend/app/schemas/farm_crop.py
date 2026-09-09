from datetime import date

from pydantic import (
    BaseModel,
    Field
)


class PlotCreateRequest(BaseModel):

    farm_id: int

    name: str = Field(
        min_length=1,
        max_length=150
    )

    area: float = Field(
        gt=0
    )

    soil_type: str | None = None

    irrigation_type: str | None = None


class CropCycleCreateRequest(BaseModel):

    crop_name: str = Field(
        min_length=1,
        max_length=150
    )

    sowing_date: date

    expected_harvest_date: date


class CropResetOtpRequest(BaseModel):

    reason: str = Field(
        min_length=3,
        max_length=500
    )


class NewCropRequest(BaseModel):

    crop_name: str = Field(
        min_length=1,
        max_length=150
    )

    sowing_date: date

    expected_harvest_date: date


class CropResetRequest(BaseModel):

    reset_code: str = Field(
        min_length=4,
        max_length=4
    )

    reason: str | None = None

    new_crop: NewCropRequest
