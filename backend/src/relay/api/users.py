from fastapi import APIRouter, Depends, Response, status
from sqlalchemy.ext.asyncio import AsyncSession

from relay.api.dependencies import get_db_session, get_current_user
from relay.core.config import get_settings
from relay.models.user import User
from relay.schemas.auth import UserResponse
from relay.schemas.users import (
    UserProfileUpdate,
    ChangePasswordRequest,
    DeleteAccountRequest,
)
from relay.services.users import (
    update_user_profile,
    change_user_password,
    delete_user_account,
)

router = APIRouter(
    prefix="/users",
    tags=["Users"],
)


@router.patch("/me", response_model=UserResponse)
async def update_profile(
    payload: UserProfileUpdate,
    session: AsyncSession = Depends(get_db_session),
    current_user: User = Depends(get_current_user),
):
    user = await update_user_profile(
        session,
        current_user,
        payload,
    )

    return user


@router.patch("/me/password", status_code=status.HTTP_200_OK)
async def change_password(
    payload: ChangePasswordRequest,
    session: AsyncSession = Depends(get_db_session),
    current_user: User = Depends(get_current_user),
):
    await change_user_password(
        session,
        current_user,
        payload,
    )

    return {"message": "Password changed successfully."}


@router.delete("/me", status_code=status.HTTP_204_NO_CONTENT)
async def delete_account(
    payload: DeleteAccountRequest,
    response: Response,
    session: AsyncSession = Depends(get_db_session),
    current_user: User = Depends(get_current_user),
):
    await delete_user_account(
        session,
        current_user,
        payload.password,
    )

    settings = get_settings()

    response.delete_cookie(
        key="refresh_token",
        path="/api/auth",
        httponly=True,
        secure=settings.cookie_secure,
        samesite="lax",
    )

    return response
