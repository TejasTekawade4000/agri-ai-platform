import asyncio

from app.websocket.connection_manager import manager


async def _broadcast(message):

    await manager.broadcast(message)


def broadcast_alert(alert):

    message = {
        "type": "new_alert",
        "alert_id": alert.id,
        "title": alert.title,
        "message": alert.message
    }

    try:

        loop = asyncio.get_event_loop()

        if loop.is_running():

            asyncio.create_task(
                _broadcast(message)
            )

        else:

            loop.run_until_complete(
                _broadcast(message)
            )

    except Exception as e:

        print("Realtime Broadcast Error:", e)