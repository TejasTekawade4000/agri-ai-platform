from fastapi import FastAPI

from app.api import sensor
from app.api import context
from app.api import rules
from app.api import auth
from app.api import protected
from app.api import websocket_api
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(
    title="Agri AI Platform",
    version="1.0.0"
)

app.include_router(
    sensor.router,
    prefix="/sensors",
    tags=["Sensors"]
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(
    context.router,
    prefix="/context",
    tags=["Context"]
)

app.include_router(
    protected.router,
    prefix="/protected",
    tags=["Protected"]
)

app.include_router(
    auth.router,
    prefix="/auth",
    tags=["Authentication"]
)

app.include_router(
    websocket_api.router,
    prefix="/ws",
    tags=["WebSocket"]
)

app.include_router(
    rules.router,
    prefix="/rules",
    tags=["Rules"]
)


@app.get("/")
def root():

    return {
        "message": "Agri AI Platform Running Successfully"
    }