from fastapi import APIRouter
from fastapi import WebSocket
from fastapi import WebSocketDisconnect

from app.websocket.connection_manager import manager


router = APIRouter()


@router.websocket("/alerts")
async def websocket_alerts(websocket: WebSocket):

    await manager.connect(websocket)

    print("WebSocket Client Connected")

    try:

        while True:

            data = await websocket.receive_text()

            print("Received:", data)

    except WebSocketDisconnect:

        manager.disconnect(websocket)

        print("WebSocket Client Disconnected")