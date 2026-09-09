import logging
from pathlib import Path

# =====================================================
# LOG DIRECTORY
# =====================================================

# Project Structure:
#
# agri_ai_platform/
# ├── backend/
# ├── frontend/
# └── runtime_logs/
#
# Logs will be stored outside the backend folder so
# uvicorn --reload doesn't continuously restart.

PROJECT_ROOT = Path(__file__).resolve().parents[3]

LOG_DIR = PROJECT_ROOT / "runtime_logs"

LOG_DIR.mkdir(
    exist_ok=True
)

LOG_FILE = LOG_DIR / "agri_ai.log"

# =====================================================
# LOG FORMAT
# =====================================================

LOG_FORMAT = (
    "%(asctime)s | "
    "%(levelname)-8s | "
    "%(name)s | "
    "%(message)s"
)

# =====================================================
# ROOT LOGGER
# =====================================================

logging.basicConfig(

    level=logging.INFO,

    format=LOG_FORMAT,

    handlers=[

        logging.FileHandler(
            LOG_FILE,
            encoding="utf-8"
        ),

        logging.StreamHandler()

    ],

    force=True
)

logger = logging.getLogger(__name__)

logger.info("=" * 80)
logger.info("Agri AI Logging Initialized")
logger.info(f"Log File : {LOG_FILE}")
logger.info("=" * 80)