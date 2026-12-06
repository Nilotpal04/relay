import secrets
from uuid import UUID
from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from relay.models.endpoint import Endpoint
from relay.schemas.endpoint import EndpointCreate
from relay.models.user import User

async def create_endpoint(
        session: AsyncSession,
        payload: EndpointCreate,
        current_user: User,
) -> Endpoint:
    endpoint = Endpoint(
        name = payload.name.strip(),
        token = secrets.token_urlsafe(32),
        user_id = current_user.id
    )

    session.add(endpoint)
    await session.commit()
    await session.refresh(endpoint)

    return endpoint

async def list_endpoints(session: AsyncSession, current_user: User) -> list[Endpoint]:
    result = await session.execute(
        select(Endpoint)
        .where(Endpoint.user_id == current_user.id)
        .order_by(Endpoint.created_at.desc())
    )
    return list(result.scalars().all())

async def get_endpoint_by_id(
        session: AsyncSession,
        endpoint_id: UUID,
        current_user: User,
) -> Endpoint | None:
    result = await session.execute(
        select(Endpoint).where(
            Endpoint.id == endpoint_id,
            Endpoint.user_id == current_user.id
      )
    )
    return result.scalar_one_or_none()

async def delete_endpoint(
        session: AsyncSession,
        endpoint: Endpoint,
        current_user: User,
) -> None:
    if endpoint.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Endpoint not found"
        )

    await session.delete(endpoint)
    await session.commit()

async def get_endpoint_by_token(
        session: AsyncSession,
        token: str
) -> Endpoint | None:
    stmt = select(Endpoint).where(Endpoint.token == token)
    result = await session.execute(stmt)
    return result.scalar_one_or_none()

