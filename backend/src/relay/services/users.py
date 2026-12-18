from uuid import UUID

from fastapi import HTTPException, status
from sqlalchemy import delete, select, update, func
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from relay.models.user import User
from relay.models.endpoint import Endpoint
from relay.models.webhook_request import WebhookRequest
from relay.models.refresh_token import RefreshToken
from relay.models.email_verification_token import EmailVerificationToken

from relay.schemas.users import (
    UserProfileUpdate,
    ChangePasswordRequest,
)
from relay.core.security import hash_password, verify_password


async def update_user_profile(
    session: AsyncSession,
    user: User,
    payload: UserProfileUpdate,
) -> User:
    updates = payload.model_dump(exclude_unset=True)

    if "username" in updates:
        existing_user = await session.scalar(
            select(User).where(
                User.username == updates["username"],
                User.id != user.id,
            )
        )

        if existing_user:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Username is already taken.",
            )

    for field, value in updates.items():
        setattr(user, field, value)

    try:
        await session.commit()
        await session.refresh(user)

        return user

    except IntegrityError:
        await session.rollback()

        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Username is already taken.",
        )


async def change_user_password(
    session: AsyncSession,
    user: User,
    payload: ChangePasswordRequest,
) -> None:
    if not verify_password(
        payload.current_password,
        user.hashed_password,
    ):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Current password is incorrect.",
        )

    if payload.current_password == payload.new_password:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="New password must be different from the current password.",
        )

    user.hashed_password = hash_password(payload.new_password)

    await session.execute(
        update(RefreshToken)
        .where(
            RefreshToken.user_id == user.id,
            RefreshToken.revoked_at.is_(None),
        )
        .values(revoked_at=func.now()).values(revoked_at=func.now())
    )

    await session.commit()


async def delete_user_account(
    session: AsyncSession,
    user: User,
    password: str,
) -> None:
    if not verify_password(password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Password is incorrect.",
        )

    try:
        endpoint_ids = select(Endpoint.id).where(
            Endpoint.user_id == user.id
        )

        await session.execute(
            delete(WebhookRequest).where(
                WebhookRequest.endpoint_id.in_(endpoint_ids)
            )
        )

        await session.execute(
            delete(Endpoint).where(
                Endpoint.user_id == user.id
            )
        )

        await session.execute(
            delete(RefreshToken).where(
                RefreshToken.user_id == user.id
            )
        )

        await session.execute(
            delete(EmailVerificationToken).where(
                EmailVerificationToken.user_id == user.id
            )
        )

        await session.execute(
            delete(User).where(User.id == user.id)
        )

        await session.commit()

    except Exception:
        await session.rollback()
        raise
