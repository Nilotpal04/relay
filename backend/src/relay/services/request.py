from uuid import UUID

from sqlalchemy import select, delete, or_, cast, Text, func
from sqlalchemy.ext.asyncio import AsyncSession

from relay.models.webhook_request import WebhookRequest

from relay.models.endpoint import Endpoint
from relay.models.user import User
from relay.services.endpoint import get_endpoint_by_id
from relay.schemas.webhook_request import WorkspaceRequestSummary

async def get_webhook_request(
    session: AsyncSession,
    request_id: UUID,
    current_user: User,
) -> WebhookRequest | None:

    result = await session.execute(
        select(WebhookRequest)
        .join(Endpoint, WebhookRequest.endpoint_id == Endpoint.id)
        .where(
            WebhookRequest.id == request_id,
            Endpoint.user_id == current_user.id,
        )
    )

    return result.scalar_one_or_none()

async def list_webhook_requests(
    session: AsyncSession,
    endpoint_id: UUID,
    current_user: User,
    limit: int = 20,
    offset: int = 0,
    method: str | None = None,
    search: str | None = None,
) -> list[WebhookRequest]:

    query = (
        select(WebhookRequest)
        .join(Endpoint, WebhookRequest.endpoint_id == Endpoint.id)
        .where(
            WebhookRequest.endpoint_id == endpoint_id,
            Endpoint.user_id == current_user.id,
        )
    )

    if method:
        query = query.where(
            WebhookRequest.method == method.upper()
        )

    if search:
        search_pattern = f"%{search.strip()}%"

        query = query.where(
            or_(
                WebhookRequest.method.ilike(search_pattern),
                WebhookRequest.content_type.ilike(search_pattern),
                WebhookRequest.source_ip.ilike(search_pattern),
                cast(WebhookRequest.headers, Text).ilike(search_pattern),
                cast(WebhookRequest.query_params, Text).ilike(search_pattern),
                func.encode(
                    WebhookRequest.body,
                    "escape",
                ).ilike(search_pattern),
            )
        )

    query = (
        query
        .order_by(WebhookRequest.received_at.desc())
        .limit(limit)
        .offset(offset)
    )

    result = await session.execute(query)

    return list(result.scalars().all())


async def clear_endpoint_requests(
    session: AsyncSession,
    endpoint_id: UUID,
    current_user: User,
) -> int | None:

    endpoint = await get_endpoint_by_id(
        session,
        endpoint_id,
        current_user,
    )

    if endpoint is None:
        return None

    result = await session.execute(
        delete(WebhookRequest)
        .where(WebhookRequest.endpoint_id == endpoint_id)
        .returning(WebhookRequest.id)
    )

    deleted_ids = result.scalars().all()

    await session.commit()

    return len(deleted_ids)

async def delete_webhook_request(
    session: AsyncSession,
    request_id: UUID,
    current_user: User,
) -> bool | None:

    request = await get_webhook_request(
        session,
        request_id,
        current_user,
    )

    if request is None:
        return None

    await session.delete(request)
    await session.commit()

    return True

async def list_workspace_requests(
    session: AsyncSession,
    current_user: User,
    limit: int = 10,
    offset: int = 0,
    method: str | None = None,
    search: str | None = None,
) -> list[WorkspaceRequestSummary]:
    stmt = (
        select(
            WebhookRequest.id,
            WebhookRequest.endpoint_id,
            Endpoint.name.label("endpoint_name"),
            WebhookRequest.method,
            WebhookRequest.content_type,
            WebhookRequest.source_ip,
            WebhookRequest.received_at,
        )
        .join(Endpoint, WebhookRequest.endpoint_id == Endpoint.id)
        .where(Endpoint.user_id == current_user.id)
        .order_by(
            WebhookRequest.received_at.desc(),
            WebhookRequest.id.desc(),
        )
        .limit(limit)
        .offset(offset)
    )

    if method is not None:
        stmt = stmt.where(WebhookRequest.method == method.upper())

    if search and search.strip():
        pattern = f"%{search.strip()}%"
        stmt = stmt.where(
            or_(
                Endpoint.name.ilike(pattern),
                WebhookRequest.content_type.ilike(pattern),
                WebhookRequest.source_ip.ilike(pattern),
            )
        )

    result = await session.execute(stmt)
    rows = result.all()

    return [
        WorkspaceRequestSummary(
            id=row.id,
            endpoint_id=row.endpoint_id,
            endpoint_name=row.endpoint_name,
            method=row.method,
            content_type=row.content_type,
            source_ip=row.source_ip,
            received_at=row.received_at,
        )
        for row in rows
    ]
