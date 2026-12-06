from uuid import UUID

from typing import cast
from sqlalchemy import select, delete, CursorResult
from sqlalchemy.ext.asyncio import AsyncSession

from relay.models.webhook_request import WebhookRequest

from relay.models.endpoint import Endpoint
from relay.models.user import User
from relay.services.endpoint import get_endpoint_by_id

async def list_webhook_requests(
        session: AsyncSession,
        endpoint_id: UUID,
        current_user: User,
        limit: int = 20,
        offset: int = 0,
) -> list[WebhookRequest]:
    result = await session.execute(
        select(WebhookRequest)
        .join(Endpoint, WebhookRequest.endpoint_id == Endpoint.id)
        .where(
            WebhookRequest.endpoint_id == endpoint_id,
            Endpoint.user_id == current_user.id
        )
        .order_by(WebhookRequest.received_at.desc())
        .limit(limit)
        .offset(offset)
    )

    return list(result.scalars().all())

async def get_webhook_request(
        session: AsyncSession,
        request_id: UUID,
        current_user: User,
) -> WebhookRequest | None :
    result = await session.execute(
        select(WebhookRequest)
        .join(Endpoint, WebhookRequest.endpoint_id == Endpoint.id)
        .where(
            WebhookRequest.id == request_id,
            Endpoint.user_id == current_user.id
        )
    )

    return result.scalar_one_or_none()

async def delete_webhook_request(
        session: AsyncSession,
        request_id: UUID,
        current_user: User,
) -> bool | None:
    request = await get_webhook_request(session, request_id, current_user)

    if request is None:
        return None

    await session.delete(request)
    await session.commit()

    return True

async def clear_endpoint_requests(
        session: AsyncSession,
        endpoint_id: UUID,
        current_user: User,
) -> int | None:
    endpoint = await get_endpoint_by_id(session, endpoint_id, current_user)
    if endpoint is None:
     return None
    
    result = await session.execute(
        delete(WebhookRequest).where(WebhookRequest.endpoint_id == endpoint_id)
    )

    await session.commit()

    cursor_result = cast(CursorResult, result)
    return cursor_result.rowcount or 0
