from datetime import datetime, timedelta, timezone

from fastapi import HTTPException, status
from sqlalchemy import select, or_, update
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from relay.models.user import User
from relay.models.refresh_token import RefreshToken
from relay.schemas.auth import RegisterRequest, LoginRequest
from relay.core.security import hash_password, verify_password
from relay.core.token import (
    create_access_token,
    create_opaque_token,
    hash_token,
)
from relay.core.config import get_settings

from relay.services.email_verification import create_email_verification_token
from relay.services.mailer import send_verification_email
import logging
logger = logging.getLogger(__name__)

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

    verification_token = await create_email_verification_token(
        session,
        new_user,
    )

    try:
        await send_verification_email(
            email=new_user.email,
            token=verification_token,
        )
    except Exception:
        logger.exception(
            "Registration succeeded, but verification email delivery failed for user %s",
            new_user.id,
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
    refresh_token = create_opaque_token()

    refresh_token_record = RefreshToken(
        user_id=user.id,
        token_hash=hash_token(refresh_token),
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

async def refresh_user_session(
        session: AsyncSession,
        refresh_token: str,
) -> tuple[User, str, str]:

    hashed_token = hash_token(refresh_token)

    result = await session.execute(
        select(RefreshToken).where(RefreshToken.token_hash == hashed_token)
        .with_for_update()
    )

    db_token = result.scalar_one_or_none()

    if db_token is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid refresh token"
        )

    if db_token.revoked_at is not None:
        revoke = (
            update(RefreshToken)
            .where(
                RefreshToken.user_id == db_token.user_id,
                RefreshToken.revoked_at.is_(None)
            )
            .values(revoked_at=datetime.now(timezone.utc))
        )
        await session.execute(revoke)
        await session.commit()

        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token reuse detected. All sessions revoked. Please log in again."
        )

    if db_token.expires_at <= datetime.now(timezone.utc):

        db_token.revoked_at = datetime.now(timezone.utc)
        await session.commit()

        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Refresh token expired"
        )

    user_result = await session.execute(
         select(User).where(User.id == db_token.user_id) )
    user = user_result.scalar_one_or_none()

    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found"
        )

    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User account is inactive"
        )
    try:

        db_token.revoked_at = datetime.now(timezone.utc)

        settings = get_settings()
        new_access_token = create_access_token(user.id)
        new_refresh_token = create_opaque_token()

        new_db_token = RefreshToken(
            user_id= user.id,
            token_hash=hash_token(new_refresh_token),
            expires_at=datetime.now(timezone.utc) + timedelta(days=settings.refresh_token_expire_days)
        )
        session.add(new_db_token)
        await session.commit()
    except Exception:
        await session.rollback()
        raise

    return user, new_access_token, new_refresh_token

async def logout_user_service(
        session: AsyncSession,
        refresh_token: str,
) -> None:

    hashed_token = hash_token(refresh_token)

    result = await session.execute(select(RefreshToken).where(RefreshToken.token_hash == hashed_token))
    db_token = result.scalar_one_or_none()

    if db_token and db_token.revoked_at is None:
        db_token.revoked_at = datetime.now(timezone.utc)
    await session.commit()
