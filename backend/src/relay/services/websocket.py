import json
import secrets
from fastapi import HTTPException, status
from uuid import UUID
from sqlalchemy.ext.asyncio import AsyncSession
from redis.asyncio import Redis

from relay.models.user import User
from relay.services.endpoint import get_endpoint_by_id

async def create_websocket_ticket(
        session: AsyncSession,
        redis: Redis,
        endpoint_id: UUID,
        current_user: User,
) -> str:
    endpoint = await get_endpoint_by_id(session, endpoint_id, current_user)
    if not endpoint:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Endpoint not found",
        )

    ticket = secrets.token_urlsafe(32)

    ticket_data = json.dumps({
        "user_id": str(current_user.id),
        "endpoint_id": str(endpoint_id),
    })

    await redis.set(
        name=f"ws_ticket:{ticket}",
        value=ticket_data,
        ex=60
    )

    return ticket
