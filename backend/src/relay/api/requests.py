from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from relay.db.session import get_db_session
from relay.services.request import (
    get_webhook_request,
    list_webhook_requests,
    clear_endpoint_requests,
    delete_webhook_request,
    list_workspace_requests
)
from relay.schemas.webhook_request import (
    WebhookRequestSummary,
    WebhookRequestDetail,
    WorkspaceRequestSummary
)

from relay.models.user import User
from relay.api.dependencies import get_current_user

router = APIRouter(prefix="/requests", tags=["Requests"])

@router.get(
    "/endpoints/{endpoint_id}/requests",
    response_model=list[WebhookRequestSummary],
)
async def list_requests_route(
    endpoint_id: UUID,
    session: AsyncSession = Depends(get_db_session),
    current_user: User = Depends(get_current_user),
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    method: str | None = Query(default=None, min_length=1, max_length=10),
    search: str | None = Query(default=None, min_length=1, max_length=200),
):
    return await list_webhook_requests(
        session=session,
        endpoint_id=endpoint_id,
        current_user=current_user,
        limit=limit,
        offset=offset,
        method=method,
        search=search,
    )

@router.get(
    "/{request_id}",
    response_model=WebhookRequestDetail
)
async def get_request_route(
    request_id: UUID,
    session: AsyncSession = Depends(get_db_session),
    current_user: User = Depends(get_current_user),
):
    webhook_request = await get_webhook_request(session, request_id, current_user)

    if not webhook_request:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Webhook request not found"
        )

    return webhook_request

@router.delete(
    "/{request_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
async def delete_request_route(
    request_id: UUID,
    session: AsyncSession = Depends(get_db_session),
    current_user: User = Depends(get_current_user),
):
    success = await delete_webhook_request(session, request_id, current_user)

    if success is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Webhook request not found",
        )

    return None

@router.delete(
    "/endpoints/{endpoint_id}/requests",
    status_code=status.HTTP_200_OK,
)
async def clear_requests_route(
    endpoint_id: UUID,
    session: AsyncSession = Depends(get_db_session),
    current_user: User = Depends(get_current_user),
):
    deleted_count = await clear_endpoint_requests(session, endpoint_id, current_user)

    if deleted_count is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Endpoint not found",
        )

    return {
        "status": "success",
        "deleted_count": deleted_count
    }

@router.get("", response_model=list[WorkspaceRequestSummary])
async def list_workspace_requests_route(
    limit: int = Query(default=10, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    method: str | None = Query(default=None, min_length=1, max_length=10),
    search: str | None = Query(default=None, min_length=1, max_length=200),
    session: AsyncSession = Depends(get_db_session),
    current_user: User = Depends(get_current_user),
) -> list[WorkspaceRequestSummary]:
    return await list_workspace_requests(
        session=session,
        current_user=current_user,
        limit=limit,
        offset=offset,
        method=method,
        search=search,
    )
