from uuid import UUID
from fastapi import APIRouter, Depends, status, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from relay.db.session import get_db_session
from relay.schemas.auth import RegisterRequest, UserResponse
from relay.services.auth import register_user_service

router = APIRouter(prefix="/auth", tags=["Authentication"])

@router.post(
    "/register",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
)
async def register_route(
    payload: RegisterRequest,
    session: AsyncSession = Depends(get_db_session),
) -> UserResponse:
    user = await register_user_service(session, payload)
    return UserResponse.model_validate(user)
