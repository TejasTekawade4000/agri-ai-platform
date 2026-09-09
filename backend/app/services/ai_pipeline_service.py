from datetime import datetime

from sqlalchemy.orm import Session

from app.core.app_logger import app_logger
from app.core.log_events import LogEvent
from app.core.log_levels import LogCategory

from app.services.packet_processor import PacketProcessor


class AIPipelineService:

    @staticmethod
    def process_packet(
        db: Session,
        imei: str,
        packet_timestamp: datetime = None
    ) -> bool:

        try:

            app_logger.info(

                LogCategory.SYSTEM,

                LogEvent.STARTUP,

                f"AI Pipeline Started | IMEI={imei}"

            )

            processor = PacketProcessor(db)

            result = processor.process_imei(

                imei=imei,

                packet_timestamp=packet_timestamp

            )

            app_logger.info(

                LogCategory.SYSTEM,

                LogEvent.PACKET_COMPLETED,

                f"AI Pipeline Completed | IMEI={imei}"

            )

            return result

        except Exception:

            app_logger.exception(

                LogCategory.SYSTEM,

                LogEvent.API_ERROR,

                f"AI Pipeline Failed | IMEI={imei}"

            )

            return False
