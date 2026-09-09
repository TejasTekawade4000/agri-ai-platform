from multiprocessing import context

from app.rule_engine.device_health import (
    check_device_health
)

from app.services.decision_service import (
    get_decision_payload
)

from fastapi import (
    APIRouter,
    Depends
)
import logging

logger = logging.getLogger(__name__)
from app.rule_engine.history_context import (
    enrich_history_context
)

from app.core.config import (
    IS_DEVELOPMENT,
    IS_PRODUCTION
)

from sqlalchemy.orm import Session

from app.rule_engine.action_aggregator import (
    build_farmer_actions
)

from app.rule_engine.temporal_engine import (
    enrich_temporal_context
)

from app.db.session import get_db

from app.rule_engine.device_health import (
    check_device_health
)

from app.rule_engine.context_engine import (
    build_sensor_context
)

from app.rule_engine.sensor_quality_engine import (
    check_sensor_quality
)

from app.rule_engine.validator import (
    validate_context
)

from app.rule_engine.evaluator import (
    run_rule_engine
)

from app.rule_engine.decision_engine import (
    build_final_decision
)

from app.services.realtime_rule_service import (
    process_device_update
)

from app.rule_engine.history_engine import (
    get_average_value,
    get_max_value,
    get_min_value,
    check_duration_above
)


router = APIRouter()

# ==================================================
# RULE ENGINE TEST
# ==================================================

@router.get("/test")
def test_rules(
    
    db: Session = Depends(get_db)

):

    payload = get_decision_payload(

        db=db,

        device_id=1,

        enable_dev_overrides=True
    )

    return payload


# ==================================================
# CONTEXT ENGINE TEST
# ==================================================

@router.get("/context-test")
def context_test(

    db: Session = Depends(get_db)
):

    context = build_sensor_context(

        db=db,

        device_id=1
    )
    context = enrich_history_context(
        db,
        context
    )

    context = enrich_temporal_context(
        context
    )


    # =================================================
    # DEVICE HEALTH CHECK
    # =================================================

    device_health = check_device_health(
        context
    )

    development_warning = None

    if (

        IS_DEVELOPMENT

        and

        len(device_health) > 0
    ):

        development_warning = (
            "Running using stale sensor data"
        )
    # =================================================
    # VALIDATE SENSOR VALUES
    # =================================================

    context, validation_errors = validate_context(
        context
    )

    sensor_quality = check_sensor_quality(

        db,

        context
    )

    return {

        "context": context,

        "device_health": device_health,

        "development_warning": development_warning,

        "sensor_quality": sensor_quality,

        "validation_errors": validation_errors
    }

@router.get("/history-test")
def history_test(

    db: Session = Depends(get_db)
):

    return {

        "humidity_avg_48h": get_average_value(
            db,
            1,
            "humidity",
            48
        ),

        "humidity_max_48h": get_max_value(
            db,
            1,
            "humidity",
            48
        ),

        "humidity_min_48h": get_min_value(
            db,
            1,
            "humidity",
            48
        ),

        "humidity_above_30_for_48h": check_duration_above(
            db,
            1,
            "humidity",
            30,
            48
        )
    }
@router.get("/process/{device_id}")
def process_device(
    device_id: int,
    db: Session = Depends(get_db)
):

    result = process_device_update(
        db=db,
        device_id=device_id
    )

    return {
        "status": "success",
        "device_id": device_id,
        "triggered_rules": len(
            result["triggered_rules"]
        )
    }