from fastapi import APIRouter, Depends

from sqlalchemy.orm import Session

from app.db.session import get_db

from app.rule_engine.context_engine import build_sensor_context


router = APIRouter()


@router.get("/{device_id}")
def get_context(device_id: int, db: Session = Depends(get_db)):

    context = build_sensor_context(db, device_id)

    return context