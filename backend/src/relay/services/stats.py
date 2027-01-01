from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import datetime, time, timezone

from relay.models.endpoint import Endpoint
from relay.models.user import User
from relay.models.webhook_request import WebhookRequest

async def get_workspace_stats(
        session: AsyncSession,
        current_user: User,
) -> dict[str, int]:

    endpoints_count_stmt = (
        select(func.count())
        .select_from(Endpoint)
        .where(Endpoint.user_id == current_user.id)
    )

    total_endpoints = await session.scalar(endpoints_count_stmt) or 0

    total_requests_stmt  = (
        select(func.count())
        .select_from(WebhookRequest)
        .join(Endpoint, WebhookRequest.endpoint_id == Endpoint.id)
        .where(Endpoint.user_id == current_user.id)
    )

    total_requests = await session.scalar(total_requests_stmt) or 0

    now = datetime.now(timezone.utc)
    today_start = datetime.combine(
        now.date(),
        time.min,
        tzinfo=timezone.utc
    )

    requests_today_stmt = (
        select(func.count())
        .select_from(WebhookRequest)
        .join(Endpoint, WebhookRequest.endpoint_id == Endpoint.id)
        .where(
            Endpoint.user_id == current_user.id,
            WebhookRequest.received_at >= today_start,
            WebhookRequest.received_at <= now,
        )
    )

    requests_today = await session.scalar(requests_today_stmt) or 0

    return {
        "total_endpoints": total_endpoints,
        "total_requests": total_requests,
        "requests_today": requests_today,
    }
