from app.db.database import engine
from app.db.database import Base

# MASTER MODELS

from app.models.crop import Crop
from app.models.crop_stage_template import CropStageTemplate
from app.models.device_master import DeviceMaster
from app.models.parameter_master import ParameterMaster
from app.models.rule_category import RuleCategory
from app.models.severity_level import SeverityLevel

# OPERATIONAL MODELS

from app.models.farmer import Farmer
from app.models.farm import Farm
from app.models.plot import Plot
from app.models.device_assignment import DeviceAssignment
from app.models.user import User

# LIFECYCLE MODELS

from app.models.crop_cycle import CropCycle
from app.models.crop_cycle_stage_status import CropCycleStageStatus

# SENSOR MODELS

from app.models.sensor_reading_raw import SensorReadingRaw
from app.models.sensor_reading_processed import SensorReadingProcessed

# RULE ENGINE MODELS

from app.models.rule import Rule
from app.models.rule_condition import RuleCondition
from app.models.rule_action import RuleAction
from app.models.active_rule_state import ActiveRuleState
from app.models.rule_execution_log import RuleExecutionLog

# EVENT MODELS

from app.models.event import Event
from app.models.event_log import EventLog

# ADVISORY MODELS

from app.models.advisory import Advisory
from app.models.advisory_template import AdvisoryTemplate

# ALERT MODELS

from app.models.alert import Alert
from app.models.notification_queue import NotificationQueue
from app.models.notification_delivery_log import NotificationDeliveryLog


Base.metadata.create_all(bind=engine)

print("All tables created successfully")
