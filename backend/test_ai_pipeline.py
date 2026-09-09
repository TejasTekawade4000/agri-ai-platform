from app.db.database import SessionLocal

from app.services.ai_pipeline_service import (
    AIPipelineService
)

db = SessionLocal()

AIPipelineService.process_packet(
    db=db,
    imei="868651062844106"
)

db.close()
