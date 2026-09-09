import os

from dotenv import load_dotenv

# Load .env from project root
load_dotenv()

APP_ENV = os.getenv("APP_ENV", "development")

IS_PRODUCTION = APP_ENV.lower() == "production"

AI_SCHEMA = os.getenv("AI_SCHEMA", "public")
