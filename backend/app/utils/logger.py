import logging

from logging.handlers import RotatingFileHandler

import os


LOG_DIR = "logs"

if not os.path.exists(LOG_DIR):

    os.makedirs(LOG_DIR)


LOG_FILE = os.path.join(
    LOG_DIR,
    "app.log"
)


ERROR_LOG_FILE = os.path.join(
    LOG_DIR,
    "error.log"
)


formatter = logging.Formatter(
    "%(asctime)s | %(levelname)s | %(name)s | %(message)s"
)


logger = logging.getLogger("agri_platform")

logger.setLevel(logging.INFO)


# CONSOLE HANDLER

console_handler = logging.StreamHandler()

console_handler.setFormatter(formatter)

logger.addHandler(console_handler)


# MAIN APP LOG

file_handler = RotatingFileHandler(
    LOG_FILE,
    maxBytes=5 * 1024 * 1024,
    backupCount=5
)

file_handler.setFormatter(formatter)

logger.addHandler(file_handler)


# ERROR LOG

error_file_handler = RotatingFileHandler(
    ERROR_LOG_FILE,
    maxBytes=5 * 1024 * 1024,
    backupCount=5
)

error_file_handler.setLevel(logging.ERROR)

error_file_handler.setFormatter(formatter)

logger.addHandler(error_file_handler)