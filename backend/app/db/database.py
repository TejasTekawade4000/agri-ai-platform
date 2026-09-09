import os

from dotenv import load_dotenv

from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base
from sqlalchemy.orm import sessionmaker

# ==========================================
# Load Environment Variables
# ==========================================

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")

if DATABASE_URL is None:
    raise RuntimeError("DATABASE_URL not found in .env")

# ==========================================
# Engine
# ==========================================

engine = create_engine(
    DATABASE_URL,

    pool_pre_ping=True,
    pool_recycle=1800,

    # Prevent uncontrolled DB connection growth
    pool_size=5,
    max_overflow=5,

    # Never wait indefinitely for a connection
    pool_timeout=10,

    # Return connections cleanly to pool
    pool_reset_on_return="rollback",

    connect_args={
        "connect_timeout": 5,
        "options": "-c statement_timeout=10000"
    }
)

# ==========================================
# Session
# ==========================================

SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

# ==========================================
# Base
# ==========================================

Base = declarative_base()

# ==========================================
# Dependency
# ==========================================

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
