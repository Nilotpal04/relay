from uuid import UUID
from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Depends, status, Query
from redis.asyncio import Redis

from relay.realtime.runtime import connection_manager
from relay.api.dependencies import get_redis
from relay.services.websocket import consume_websocket_ticket

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from relay.db.session import get_db_session
from relay.models.user import User
from relay.models.endpoint import Endpoint

router = APIRouter(prefix="/ws", tags=["websocket"])

@router.websocket("/endpoints/{endpoint_id}")
async def endpoint_websocket(
    websocket: WebSocket,
    endpoint_id: UUID,
    ticket: str = Query(...),
    session: AsyncSession = Depends(get_db_session),
    redis: Redis = Depends(get_redis),
):

    ticket_data = await consume_websocket_ticket(redis, ticket)

    if ticket_data is None:
        await websocket.close(code=status.WS_1008_POLICY_VIOLATION)
        return


    if ticket_data["endpoint_id"] != str(endpoint_id):
        await websocket.close(code=status.WS_1008_POLICY_VIOLATION)
        return


    try:
        user_id = UUID(ticket_data["user_id"])
    except (ValueError, KeyError):
        await websocket.close(code=status.WS_1008_POLICY_VIOLATION)
        return

    statement = (
        select(Endpoint.id)
        .join(User, Endpoint.user_id == User.id)
        .where(
            Endpoint.id == endpoint_id,
            User.id == user_id,
            User.is_active.is_(True),
        )
    )

    result = await session.execute(statement)
    endpoint = result.scalar_one_or_none()

    if endpoint is None:
        await websocket.close(code=status.WS_1008_POLICY_VIOLATION)
        return
    
    connection_manager.connect(websocket, endpoint_id)

    try:
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        connection_manager.disconnect(websocket, endpoint_id)
