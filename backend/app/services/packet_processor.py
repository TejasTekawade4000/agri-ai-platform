import time
from datetime import datetime

from sqlalchemy.orm import Session

from app.services.decision_service import get_decision_payload
from app.services.device_lookup_service import DeviceLookupService
from app.services.packet_registry_service import PacketRegistryService
from app.core.app_logger import app_logger
from app.core.log_levels import LogCategory
from app.core.log_events import LogEvent


class PacketProcessor:
    """
    Production entry point.

    Every newly stored sensor packet
    should pass through this processor.
    """

    def __init__(self, db: Session):
        self.db = db

    # =====================================================
    # PROCESS USING DEVICE ID
    # =====================================================

    def process_device(
        self,
        device_id: int
    ):

        app_logger.rule_engine_started(
            device_id
        )

        result = get_decision_payload(

            db=self.db,

            device_id=device_id,

            enable_dev_overrides=False

        )

        app_logger.info(

            LogCategory.SYSTEM,

            LogEvent.PACKET_COMPLETED,

            f"Decision Engine Finished | Device={device_id}"

        )

        return result

    # =====================================================
    # PROCESS USING IMEI
    # =====================================================

    def process_imei(

        self,

        imei: str,

        packet_timestamp: datetime = None

    ):

        start_time = time.perf_counter()

        app_logger.packet_received(

            imei,

            packet_timestamp

        )
    

        lookup = DeviceLookupService(
            self.db
        )

        device_id = lookup.get_device_id(
            imei
        )

        if device_id is None:

            app_logger.warning(

                LogCategory.DEVICE,

                LogEvent.PACKET_RECEIVED,

                f"Unknown IMEI={imei}"

            )

            return {

                "status": "unknown_device"

            }

        app_logger.device_resolved(

            imei,

            device_id

        )

        # =====================================================
        # DEVELOPMENT MODE
        # =====================================================

        if packet_timestamp is None:

            app_logger.info(

                LogCategory.SYSTEM,

                LogEvent.STARTUP,

                "Development Mode"

            )

            result = self.process_device(
                device_id
            )

            elapsed = time.perf_counter() - start_time

            app_logger.packet_completed(

                device_id,

                elapsed

            )
            return result

        registry = PacketRegistryService(
            self.db
        )

        app_logger.info(

            LogCategory.PACKET,

            LogEvent.PACKET_RECEIVED,

            "Checking duplicate packet registry"

        )
        # =====================================================
        # DUPLICATE PACKET CHECK
        # =====================================================

        if registry.is_processed(

            device_id,

            packet_timestamp

        ):

            elapsed = time.perf_counter() - start_time

            app_logger.packet_duplicate(

                device_id

            )

            app_logger.packet_completed(

                device_id,

                elapsed

            )

            return {

                "status": "already_processed"

            }

        # =====================================================
        # RULE ENGINE
        # =====================================================

        try:

            app_logger.rule_engine_started(
                device_id
            )

            result = self.process_device(
                device_id
            )

            app_logger.rule_summary(

                evaluated=0,

                triggered=len(

                    result["triggered_rules"]

                )

            )

            registry.register(

                device_id,

                packet_timestamp

            )

            self.db.commit()

            elapsed = time.perf_counter() - start_time

            app_logger.db_commit(

                "Packet committed"

            )

            app_logger.packet_completed(

                device_id,

                elapsed
 
            )
            return result

        except Exception:

            self.db.rollback()

            elapsed = time.perf_counter() - start_time

            app_logger.exception(

                LogCategory.SYSTEM,

                LogEvent.API_ERROR,

                f"Packet processing failed "

                f"Device={device_id} "

                f"Time={elapsed:.3f}s"

            )

            raise