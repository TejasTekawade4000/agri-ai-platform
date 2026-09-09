import os

APP_ENV = os.getenv(
    "APP_ENV",
    "development"
)

IS_DEVELOPMENT = (
    APP_ENV == "development"
)

IS_PRODUCTION = (
    APP_ENV == "production"
)