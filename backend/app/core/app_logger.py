import logging

from app.core.log_levels import LogCategory
from app.core.log_events import LogEvent


logger = logging.getLogger("AgriAI")


class AppLogger:

    # ==========================================================
    # GENERIC METHODS
    # ==========================================================

    def info(self, category, event, message):

        logger.info(
            f"[{category}] [{event}] {message}"
        )

    def warning(self, category, event, message):

        logger.warning(
            f"[{category}] [{event}] {message}"
        )

    def error(self, category, event, message):

        logger.error(
            f"[{category}] [{event}] {message}"
        )

    def exception(self, category, event, message):

        logger.exception(
            f"[{category}] [{event}] {message}"
        )

    # ==========================================================
    # API
    # ==========================================================

    def api_request(self, endpoint):

        self.info(

            LogCategory.API,

            LogEvent.API_REQUEST,

            endpoint

        )

    def api_response(self, endpoint):

        self.info(

            LogCategory.API,

            LogEvent.API_RESPONSE,

            endpoint

        )

    def api_error(self, endpoint, message):

        self.error(

            LogCategory.API,

            LogEvent.API_ERROR,

            f"{endpoint} | {message}"

        )

    # ==========================================================
    # PACKET PROCESSING
    # ==========================================================

    def packet_received(

        self,

        imei,

        packet_timestamp

    ):

        self.info(

            LogCategory.PACKET,

            LogEvent.PACKET_RECEIVED,

            f"IMEI={imei} | Timestamp={packet_timestamp}"

        )

    def packet_duplicate(

        self,

        device_id

    ):

        self.warning(

            LogCategory.PACKET,

            LogEvent.PACKET_DUPLICATE,

            f"Device={device_id}"

        )

    def packet_completed(

        self,

        device_id,

        elapsed

    ):

        self.info(

            LogCategory.PACKET,

            LogEvent.PACKET_COMPLETED,

            f"Device={device_id} | Time={elapsed:.3f}s"

        )

    # ==========================================================
    # DEVICE
    # ==========================================================

    def device_resolved(

        self,

        imei,

        device_id

    ):

        self.info(

            LogCategory.DEVICE,

            LogEvent.PACKET_RECEIVED,

            f"IMEI={imei} -> Device={device_id}"

        )

    # ==========================================================
    # RULE ENGINE
    # ==========================================================

    def rule_engine_started(

        self,

        device_id

    ):

        self.info(

            LogCategory.RULE_ENGINE,

            LogEvent.RULE_TRIGGERED,

            f"Starting evaluation | Device={device_id}"

        )

    def rule_triggered(

        self,

        rule_code

    ):

        self.info(

            LogCategory.RULE_ENGINE,

            LogEvent.RULE_TRIGGERED,

            rule_code

        )

    def rule_duplicate(

        self,

        rule_code

    ):

        self.warning(

            LogCategory.RULE_ENGINE,

            LogEvent.RULE_SKIPPED,

            f"Duplicate suppressed | {rule_code}"

        )

    def rule_summary(

        self,

        evaluated,

        triggered

    ):

        self.info(

            LogCategory.RULE_ENGINE,

            LogEvent.RULE_SUMMARY,

            f"Evaluated={evaluated} | Triggered={triggered}"

        )

    # ==========================================================
    # DATABASE
    # ==========================================================

    def db_commit(

        self,

        message="Transaction committed"

    ):

        self.info(

            LogCategory.DATABASE,

            LogEvent.DB_COMMIT,

            message

        )

    def db_rollback(

        self,

        message="Transaction rolled back"

    ):

        self.warning(

            LogCategory.DATABASE,

            LogEvent.DB_ROLLBACK,

            message

        )

    # ==========================================================
    # NOTIFICATION
    # ==========================================================

    def notification_sent(

        self,

        notification_id

    ):

        self.info(

            LogCategory.NOTIFICATION,

            LogEvent.NOTIFICATION_SENT,

            f"Notification={notification_id}"

        )

    def notification_failed(

        self,

        notification_id

    ):

        self.warning(

            LogCategory.NOTIFICATION,

            LogEvent.NOTIFICATION_FAILED,

            f"Notification={notification_id}"

        )

    # ==========================================================
    # SYSTEM
    # ==========================================================

    def startup(

        self,

        message

    ):

        self.info(

            LogCategory.SYSTEM,

            LogEvent.STARTUP,

            message

        )

    def shutdown(

        self,

        message

    ):

        self.info(

            LogCategory.SYSTEM,

            LogEvent.SHUTDOWN,

            message

        )

    # ==========================================================
    # RULE STATE
    # ==========================================================

    def active_rule_created(
        self,
        rule_code
    ):

        self.info(

            LogCategory.RULE_ENGINE,

            "ACTIVE_RULE_CREATED",

            f"Rule={rule_code}"

        )

    def active_rule_removed(
        self,
        rule_id
    ):

        self.info(

            LogCategory.RULE_ENGINE,

            "ACTIVE_RULE_REMOVED",

            f"RuleId={rule_id}"

        )

    def rule_engine_completed(
        self,
        triggered_rules
    ):

        self.info(

            LogCategory.RULE_ENGINE,

            "RULE_ENGINE_COMPLETED",

            f"Triggered={triggered_rules}"

        )

    # ==========================================================
    # EVENTS
    # ==========================================================

    def event_created(
        self,
        event_id,
        rule_code
    ):

        self.info(

            LogCategory.EVENT,

            "EVENT_CREATED",

            f"Event={event_id} | Rule={rule_code}"

        )

    # ==========================================================
    # ADVISORIES
    # ==========================================================

    def advisory_created(
        self,
        advisory_id,
        rule_code
    ):

        self.info(

            LogCategory.ADVISORY,

            "ADVISORY_CREATED",

            f"Advisory={advisory_id} | Rule={rule_code}"

        )

    # ==========================================================
    # ALERTS
    # ==========================================================

    def alert_created(
        self,
        alert_id,
        rule_code
    ):

        self.info(

            LogCategory.ALERT,

            "ALERT_CREATED",

            f"Alert={alert_id} | Rule={rule_code}"

        )

    # ==========================================================
    # AUDIT
    # ==========================================================

    def audit_logged(
        self,
        rule_code
    ):

        self.info(

            LogCategory.SYSTEM,

            "AUDIT",

            f"Rule={rule_code}"

        )
app_logger = AppLogger()
