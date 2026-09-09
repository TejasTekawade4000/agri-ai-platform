import os
from datetime import date

from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    Query
)

from sqlalchemy.orm import Session

from app.db.session import get_db

from app.models.farmer import Farmer
from app.models.farm import Farm
from app.models.plot import Plot
from app.models.crop import Crop
from app.models.crop_cycle import CropCycle

from app.schemas.farm_crop import (
    PlotCreateRequest,
    CropCycleCreateRequest,
    CropResetOtpRequest,
    CropResetRequest
)

from app.services.crop_management_service import (
    create_crop_cycle,
    get_active_crop_cycle,
    cancel_crop_cycle
)

from app.services.crop_reset_otp_service import (
    create_crop_reset_challenge,
    verify_crop_reset_otp,
    mask_phone
)

from app.lifecycle.lifecycle_service import (
    get_crop_lifecycle
)


router = APIRouter(
    prefix="/farmers/{farmer_id}",
    tags=["Farmer Crop Management"]
)


# ============================================================
# CROP RESET CODE
# Demo implementation.
# Can later be overridden using CROP_RESET_CODE environment var.
# ============================================================

CROP_RESET_CODE = os.getenv(
    "CROP_RESET_CODE",
    "2468"
)


# ============================================================
# HELPERS
# ============================================================

def require_farmer(
    db,
    farmer_id
):

    farmer = (
        db.query(Farmer)
        .filter(
            Farmer.id
            == farmer_id
        )
        .first()
    )

    if not farmer:

        raise HTTPException(
            status_code=404,
            detail="Farmer not found"
        )

    return farmer


def require_farmer_farm(
    db,
    farmer_id,
    farm_id
):

    farm = (
        db.query(Farm)
        .filter(
            Farm.id
            == farm_id,

            Farm.farmer_id
            == farmer_id
        )
        .first()
    )

    if not farm:

        raise HTTPException(
            status_code=404,
            detail=(
                "Farm not found for farmer"
            )
        )

    return farm


def require_farmer_plot(
    db,
    farmer_id,
    plot_id
):

    row = (
        db.query(
            Plot,
            Farm
        )
        .join(
            Farm,
            Farm.id
            == Plot.farm_id
        )
        .filter(
            Plot.id
            == plot_id,

            Farm.farmer_id
            == farmer_id
        )
        .first()
    )

    if not row:

        raise HTTPException(
            status_code=404,
            detail=(
                "Plot not found for farmer"
            )
        )

    return row[0]


def serialize_crop_cycle(
    db,
    cycle
):

    crop = (
        db.query(Crop)
        .filter(
            Crop.id
            == cycle.crop_id
        )
        .first()
    )

    lifecycle = None

    if cycle.status == "active":

        try:

            lifecycle = (
                get_crop_lifecycle(
                    db=db,
                    crop_cycle=cycle
                )
            )

        except Exception:

            lifecycle = None

    return {

        "crop_cycle_id":
            cycle.id,

        "plot_id":
            cycle.plot_id,

        "crop_id":
            cycle.crop_id,

        "crop_name":
            (
                crop.name
                if crop
                else None
            ),

        "sowing_date":
            cycle.sowing_date,

        "expected_harvest_date":
            cycle.expected_harvest_date,

        "actual_harvest_date":
            cycle.actual_harvest_date,

        "status":
            cycle.status,

        "ended_at":
            cycle.ended_at,

        "end_reason":
            cycle.end_reason,

        "current_day":
            (
                lifecycle.get(
                    "current_day"
                )
                if lifecycle
                else None
            ),

        "current_stage":
            (
                lifecycle.get(
                    "current_stage"
                )
                if lifecycle
                else None
            )
    }


# ============================================================
# CREATE PLOT
# ============================================================

@router.post(
    "/plots"
)
def create_plot(
    farmer_id: int,
    request: PlotCreateRequest,
    db: Session = Depends(get_db)
):

    # ============================================================
    # FARMER VALIDATION
    # ============================================================

    require_farmer(
        db,
        farmer_id
    )

    # ============================================================
    # FARM OWNERSHIP VALIDATION
    # ============================================================

    require_farmer_farm(
        db,
        farmer_id,
        request.farm_id
    )

    # ============================================================
    # INPUT NORMALIZATION
    # ============================================================

    plot_name = request.name.strip()

    if not plot_name:

        raise HTTPException(
            status_code=400,
            detail="Plot name is required"
        )

    # ============================================================
    # OPTIONAL DUPLICATE CHECK
    # Same farmer/farm should not accidentally create
    # identical plot names through repeated button clicks.
    # ============================================================

    existing = (
        db.query(Plot)
        .filter(
            Plot.farm_id == request.farm_id,
            Plot.plot_name.ilike(plot_name)
        )
        .first()
    )

    if existing:

        raise HTTPException(
            status_code=409,
            detail="A plot with this name already exists in the farm"
        )

    # ============================================================
    # CREATE PLOT
    # Actual ORM columns:
    # plot_name
    # area_acres
    # ============================================================

    plot = Plot(

        farm_id=
            request.farm_id,

        plot_name=
            plot_name,

        area_acres=
            request.area,

        soil_type=
            request.soil_type,

        irrigation_type=
            request.irrigation_type
    )

    try:

        db.add(
            plot
        )

        db.commit()

        db.refresh(
            plot
        )

    except Exception:

        db.rollback()

        raise

    # ============================================================
    # RESPONSE
    # Frontend names stay simple: name / area
    # ============================================================

    return {

        "status":
            "success",

        "message":
            "Plot created successfully",

        "plot": {

            "id":
                plot.id,

            "farmer_id":
                farmer_id,

            "farm_id":
                plot.farm_id,

            "name":
                plot.plot_name,

            "area":
                plot.area_acres,

            "area_unit":
                "acre",

            "soil_type":
                plot.soil_type,

            "irrigation_type":
                plot.irrigation_type
        }
    }


# ============================================================
# LIST PLOTS
# ============================================================

@router.get(
    "/plots"
)
def list_plots(
    farmer_id: int,
    db: Session = Depends(get_db)
):

    require_farmer(
        db,
        farmer_id
    )

    rows = (
        db.query(
            Plot
        )
        .join(
            Farm,
            Farm.id
            == Plot.farm_id
        )
        .filter(
            Farm.farmer_id
            == farmer_id
        )
        .order_by(
            Plot.id
        )
        .all()
    )

    result = []

    for plot in rows:

        current = (
            get_active_crop_cycle(
                db=db,
                plot_id=plot.id
            )
        )

        result.append({

            "id":
                plot.id,

            "farm_id":
                plot.farm_id,

            "name":
                plot.plot_name,

            "area":
                plot.area_acres,

            "soil_type":
                plot.soil_type,

            "irrigation_type":
                plot.irrigation_type,

            "active_crop":
                (
                    serialize_crop_cycle(
                        db,
                        current
                    )
                    if current
                    else None
                )
        })

    return {

        "status":
            "success",

        "farmer_id":
            farmer_id,

        "count":
            len(result),

        "plots":
            result
    }


# ============================================================
# START NEW CROP CYCLE
# ============================================================

@router.post(
    "/plots/{plot_id}/crop-cycle"
)
def start_crop_cycle(
    farmer_id: int,
    plot_id: int,
    request: CropCycleCreateRequest,
    db: Session = Depends(get_db)
):

    require_farmer(
        db,
        farmer_id
    )

    require_farmer_plot(
        db,
        farmer_id,
        plot_id
    )

    try:

        cycle, crop, new_crop = (
            create_crop_cycle(

                db=db,

                plot_id=
                    plot_id,

                crop_name=
                    request.crop_name,

                sowing_date=
                    request.sowing_date,

                expected_harvest_date=
                    request.expected_harvest_date
            )
        )

        db.commit()

        db.refresh(
            cycle
        )

    except RuntimeError as exc:

        db.rollback()

        raise HTTPException(
            status_code=409,
            detail=str(exc)
        )

    except ValueError as exc:

        db.rollback()

        raise HTTPException(
            status_code=400,
            detail=str(exc)
        )

    except Exception:

        db.rollback()

        raise

    return {

        "status":
            "success",

        "message":
            "Crop cycle started successfully",

        "crop": {

            "crop_id":
                crop.id,

            "crop_name":
                crop.name,

            "new_crop_created":
                new_crop
        },

        "crop_cycle":
            serialize_crop_cycle(
                db,
                cycle
            )
    }


# ============================================================
# CURRENT CROP
# ============================================================

@router.get(
    "/plots/{plot_id}/crop-cycle/current"
)
def current_crop_cycle(
    farmer_id: int,
    plot_id: int,
    db: Session = Depends(get_db)
):

    require_farmer_plot(
        db,
        farmer_id,
        plot_id
    )

    cycle = (
        get_active_crop_cycle(
            db=db,
            plot_id=plot_id
        )
    )

    if cycle is None:

        return {

            "status":
                "success",

            "farmer_id":
                farmer_id,

            "plot_id":
                plot_id,

            "crop_cycle":
                None
        }

    return {

        "status":
            "success",

        "farmer_id":
            farmer_id,

        "plot_id":
            plot_id,

        "crop_cycle":
            serialize_crop_cycle(
                db,
                cycle
            )
    }


# ============================================================
# CROP HISTORY
# ============================================================

@router.get(
    "/plots/{plot_id}/crop-cycles"
)
def crop_cycle_history(
    farmer_id: int,
    plot_id: int,
    limit: int = Query(
        50,
        ge=1,
        le=500
    ),
    db: Session = Depends(get_db)
):

    require_farmer_plot(
        db,
        farmer_id,
        plot_id
    )

    rows = (
        db.query(
            CropCycle
        )
        .filter(
            CropCycle.plot_id
            == plot_id
        )
        .order_by(
            CropCycle.id.desc()
        )
        .limit(limit)
        .all()
    )

    return {

        "status":
            "success",

        "farmer_id":
            farmer_id,

        "plot_id":
            plot_id,

        "count":
            len(rows),

        "crop_cycles": [
            serialize_crop_cycle(
                db,
                row
            )
            for row in rows
        ]
    }


# ============================================================
# REQUEST CROP RESET OTP
# ============================================================

@router.post(
    "/plots/{plot_id}/crop-cycle/reset/request-otp"
)
def request_crop_reset_otp(
    farmer_id: int,
    plot_id: int,
    request: CropResetOtpRequest,
    db: Session = Depends(get_db)
):

    farmer = require_farmer(
        db,
        farmer_id
    )

    require_farmer_plot(
        db,
        farmer_id,
        plot_id
    )

    cycle = (
        get_active_crop_cycle(
            db=db,
            plot_id=plot_id
        )
    )

    if not cycle:

        raise HTTPException(
            status_code=409,
            detail=(
                "No active crop cycle "
                "exists for this plot"
            )
        )

    # Adjust this attribute if your Farmer model
    # calls the registered number mobile_number
    # instead of phone_number.

    phone = (
        getattr(
            farmer,
            "phone_number",
            None
        )
        or
        getattr(
            farmer,
            "mobile_number",
            None
        )
        or
        getattr(
            farmer,
            "phone",
            None
        )
    )

    if not phone:

        raise HTTPException(
            status_code=409,
            detail=(
                "Farmer does not have a "
                "registered mobile number"
            )
        )

    challenge = (
        create_crop_reset_challenge(

            db=db,

            farmer_id=
                farmer_id,

            plot_id=
                plot_id,

            crop_cycle_id=
                cycle.id,

            phone=
                phone,

            reason=
                request.reason
        )
    )

    return {

        "status":
            "success",

        "message":
            (
                "Verification code sent "
                "to registered mobile number"
            ),

        "challenge_id":
            challenge.challenge_uuid,

        "expires_in_seconds":
            300,

        "phone_masked":
            mask_phone(
                phone
            )
    }


# ============================================================
# RESET / REPLACE ACTIVE CROP
# ============================================================

@router.post(
    "/plots/{plot_id}/crop-cycle/reset"
)
def reset_crop_cycle(
    farmer_id: int,
    plot_id: int,
    request: CropResetRequest,
    db: Session = Depends(get_db)
):

    require_farmer(
        db,
        farmer_id
    )

    require_farmer_plot(
        db,
        farmer_id,
        plot_id
    )

    old_cycle = (
        get_active_crop_cycle(
            db=db,
            plot_id=plot_id
        )
    )

    if old_cycle is None:

        raise HTTPException(
            status_code=409,
            detail=(
                "No active crop cycle exists"
            )
        )

    try:

        # ====================================================
        # SIMPLE 4-DIGIT CROP RESET VERIFICATION
        # ====================================================

        if request.reset_code != CROP_RESET_CODE:

            raise HTTPException(
                status_code=400,
                detail="Invalid crop reset code"
            )

        reason = (
            request.reason
            or
            "FARMER_REQUEST"
        )

        # ----------------------------------------------------
        # CLOSE OLD CROP
        # ----------------------------------------------------

        cancel_crop_cycle(

            db=db,

            cycle=
                old_cycle,

            farmer_id=
                farmer_id,

            reason=
                reason
        )

        # ----------------------------------------------------
        # RESOLVE OLD ACTIVE EVENTS / ADVISORIES
        # ----------------------------------------------------

        from app.models.event import Event
        from app.models.advisory import Advisory

        active_events = (
            db.query(Event)
            .filter(
                Event.plot_id
                == plot_id,

                Event.status
                == "active"
            )
            .all()
        )

        for event in active_events:

            event.status = (
                "resolved"
            )

            advisories = (
                db.query(
                    Advisory
                )
                .filter(
                    Advisory.event_id
                    == event.id,

                    Advisory.status
                    == "active"
                )
                .all()
            )

            for advisory in advisories:

                advisory.status = (
                    "resolved"
                )

        # ----------------------------------------------------
        # CREATE NEW CROP
        # ----------------------------------------------------

        new_cycle, crop, new_crop = (
            create_crop_cycle(

                db=db,

                plot_id=
                    plot_id,

                crop_name=
                    request
                    .new_crop
                    .crop_name,

                sowing_date=
                    request
                    .new_crop
                    .sowing_date,

                expected_harvest_date=
                    request
                    .new_crop
                    .expected_harvest_date
            )
        )

        db.commit()

        db.refresh(
            new_cycle
        )

    except ValueError as exc:

        db.rollback()

        raise HTTPException(
            status_code=400,
            detail=str(exc)
        )

    except Exception:

        db.rollback()

        raise

    return {

        "status":
            "success",

        "message":
            (
                "Previous crop cycle cancelled "
                "and new crop cycle started"
            ),

        "previous_crop": {

            "crop_cycle_id":
                old_cycle.id,

            "status":
                "cancelled",

            "reason":
                reason
        },

        "new_crop": {

            "crop_id":
                crop.id,

            "crop_name":
                crop.name,

            "new_crop_created":
                new_crop
        },

        "crop_cycle":
            serialize_crop_cycle(
                db,
                new_cycle
            )
    }
