from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

# ==================================================
# CORE / SECURITY APIs
# ==================================================

from app.api import auth
from app.api import protected
from app.api import websocket_api

# ==================================================
# API V1
# ==================================================

from app.api.v1 import farmers
from app.api.v1 import sensors
from app.api.v1 import farmer_platform
from app.api.v1 import irrigation
from app.api.v1 import farm_crop_management
from app.api.v1 import admin as admin_v1

import app.core.logging_config


# ==================================================
# APPLICATION
# ==================================================

app = FastAPI(
    title="Agri AI Platform",
    version="1.0.0"
)


# ==================================================
# CORS
# ==================================================

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ==================================================
# AUTHENTICATION
# ==================================================

app.include_router(
    auth.router,
    prefix="/auth",
    tags=["Authentication"]
)


# ==================================================
# PROTECTED APIs
# ==================================================

app.include_router(
    protected.router,
    prefix="/protected",
    tags=["Protected"]
)


# ==================================================
# WEBSOCKET
# ==================================================

app.include_router(
    websocket_api.router,
    prefix="/ws",
    tags=["WebSocket"]
)


# ==================================================
# API V1 - FARMER DASHBOARD
# ==================================================

app.include_router(
    farmers.router,
    prefix="/api/v1"
)


# ==================================================
# API V1 - SENSOR APIs
# ==================================================

app.include_router(
    sensors.router,
    prefix="/api/v1"
)


# ==================================================
# API V1 - FARMER PLATFORM
# ==================================================

app.include_router(
    farmer_platform.router,
    prefix="/api/v1"
)


# ==================================================
# API V1 - ADMIN
# ==================================================

app.include_router(
    admin_v1.router,
    prefix="/api/v1"
)


# ==================================================
# ROOT / HEALTH CHECK
# ==================================================

# ==================================================
# API V1 - IRRIGATION CONTROLLER
# ==================================================

app.include_router(
    irrigation.router,
    prefix="/api/v1"
)


# ==================================================
# FARM / CROP MANAGEMENT
# ==================================================

app.include_router(
    farm_crop_management.router,
    prefix="/api/v1"
)


@app.get("/")
def root():

    return {
        "status": "success",
        "service": "Agri AI Platform",
        "version": "1.0.0"
    }
