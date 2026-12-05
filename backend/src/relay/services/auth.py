from datetime import datetime, timedelta, timezone

from fastapi import HTTPException, status
from sqlalchemy import select, or_
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from relay.models.user import User
from relay.models.refresh_token import RefreshToken
from relay.schemas.auth import RegisterRequest, LoginRequest
from relay.core.security import hash_password, verify_password
from relay.core.token import (
    create_access_token,
    create_refresh_token,
    hash_refresh_token,
)
from relay.core.config import get_settings


async def register_user_service(
        session: AsyncSession,
        payload: RegisterRequest
) -> User:
    normalize_email = payload.email.lower()
    normalize_username = payload.username.lower()

    result = await session.execute(
        select(User).where(
            or_(
                User.email == normalize_email,
                User.username == normalize_username
            )
        )
    )
    existing_users = result.scalars().all()

    email_exists = any(user.email == normalize_email for user in existing_users)
    username_exists = any(user.username == normalize_username for user in existing_users)

    if email_exists and username_exists:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Email and username are both already taken"
        )
    elif email_exists:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Email already registered"
        )
    elif username_exists:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Username already taken"
        )

    hashed_pw = hash_password(payload.password)

    new_user = User(
        name=payload.name,
        username=normalize_username,
        email=normalize_email,
        hashed_password=hashed_pw,
        is_active=True
    )

    session.add(new_user)
    try:
        await session.commit()
        await session.refresh(new_user)
    except IntegrityError:
        await session.rollback()

        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Email or username already exists"
        )

    return new_user


async def login_user_service(
    session: AsyncSession,
    payload: LoginRequest,
) -> tuple[User, str, str]:

    identifier = payload.identifier.strip().lower()

    result = await session.execute(
        select(User).where(
            or_(
                User.email == identifier,
                User.username == identifier,
            )
        )
    )

    users = result.scalars().all()

    if len(users) != 1:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email/username or password",
        )

    user = users[0]

    if not verify_password(payload.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email/username or password",
        )

    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Account is inactive",
        )

    settings = get_settings()

    access_token = create_access_token(user.id)
    refresh_token = create_refresh_token()

    refresh_token_record = RefreshToken(
        user_id=user.id,
        token_hash=hash_refresh_token(refresh_token),
        expires_at=datetime.now(timezone.utc)
        + timedelta(days=settings.refresh_token_expire_days),
    )

    session.add(refresh_token_record)

    try:
        await session.commit()
    except Exception:
        await session.rollback()
        raise

    return user, access_token, refresh_token
