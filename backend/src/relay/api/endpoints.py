from uuid import UUID
from relay.models.user import User

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from relay.db.session import get_db_session
from relay.schemas.endpoint import EndpointCreate, EndpointResponse
from relay.services.endpoint import (
    create_endpoint,
    list_endpoints,
    get_endpoint_by_id,
    delete_endpoint,
)

from relay.api.dependencies import get_current_user

router = APIRouter(prefix="/endpoints", tags=["Endpoints"])


@router.post(
    "",
    response_model=EndpointResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_endpoint_route(
    payload: EndpointCreate,
    session: AsyncSession = Depends(get_db_session),
    current_user: User = Depends(get_current_user)
) -> EndpointResponse:
    endpoint = await create_endpoint(session, payload, current_user)
    return EndpointResponse.model_validate(endpoint)


@router.get("", response_model=list[EndpointResponse])
async def list_endpoints_route(
    session: AsyncSession = Depends(get_db_session),
    current_user: User = Depends(get_current_user)
) -> list[EndpointResponse]:
    endpoints = await list_endpoints(session, current_user)
    return [EndpointResponse.model_validate(e) for e in endpoints]


@router.get("/{endpoint_id}", response_model=EndpointResponse)
async def get_endpoint_route(
    endpoint_id: UUID,
    session: AsyncSession = Depends(get_db_session),
    current_user: User = Depends(get_current_user)
) -> EndpointResponse:
    endpoint = await get_endpoint_by_id(session, endpoint_id, current_user)

    if endpoint is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Endpoint not found",
        )

    return EndpointResponse.model_validate(endpoint)


@router.delete(
    "/{endpoint_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
async def delete_endpoint_route(
    endpoint_id: UUID,
    session: AsyncSession = Depends(get_db_session),
    current_user: User = Depends(get_current_user)
) -> None:
    endpoint = await get_endpoint_by_id(session, endpoint_id, current_user)

    if endpoint is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Endpoint not found",
        )

    await delete_endpoint(session, endpoint, current_user)
