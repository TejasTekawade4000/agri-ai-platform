from app.db.database import SessionLocal
from app.services.ai_pipeline_service import AIPipelineService


def run_ai(imei):

    db = SessionLocal()

    try:

        AIPipelineService.process_packet(
            db=db,
            imei=imei
        )

    finally:

        db.close()
