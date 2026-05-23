from fastapi import APIRouter

from app.rule_engine.evaluator import run_rule_engine


router = APIRouter()


@router.get("/test")
def test_rules():

    sample_context = {
        "humidity": 90,
        "temperature": 32
    }

    from app.db.database import SessionLocal

    db = SessionLocal()

    results = run_rule_engine(db, sample_context)

    db.close()

    return results