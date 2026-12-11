from datetime import datetime, timedelta, timezone
from fastapi import HTTPException, status
from sqlalchemy import update, select
from sqlalchemy.ext.asyncio import AsyncSession

from relay.models.user import User
from relay.models.email_verification_token import EmailVerificationToken
from relay.core.token import create_opaque_token, hash_token


async def create_email_verification_token(
    session: AsyncSession,
    user: User,
) -> str:
    now = datetime.now(timezone.utc)

    raw_token = create_opaque_token(nbytes=32)

    hashed_token = hash_token(raw_token)

    await session.execute(
        update(EmailVerificationToken)
        .where(
            EmailVerificationToken.user_id == user.id,
            EmailVerificationToken.used_at.is_(None),
        )
        .values(used_at=now)
    )

    verification_token = EmailVerificationToken(
        user_id=user.id,
        token_hash=hashed_token,
        expires_at=now + timedelta(minutes=30),
    )

    session.add(verification_token)

    try:
        await session.commit()
    except Exception:
        await session.rollback()
        raise

    return raw_token

async def verify_email_token(
    session: AsyncSession,
    raw_token: str,
) -> User:

    hashed_token = hash_token(raw_token)

    result = await session.execute(
        select(EmailVerificationToken)
        .where(EmailVerificationToken.token_hash == hashed_token)
        .with_for_update()
    )

    db_token = result.scalar_one_or_none()

    if db_token is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid verification token"
        )

    if db_token.used_at is not None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Verification token has already been used"
        )

    if db_token.revoked_at is not None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Verification token has been superseded by a newer one"
        )

    if db_token.expires_at <= datetime.now(timezone.utc):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Verification token has expired"
        )

    user_stmt = select(User).where(User.id == db_token.user_id)
    user_result = await session.execute(user_stmt)
    user = user_result.scalar_one_or_none()

    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )

    try:
        now = datetime.now(timezone.utc)

        db_token.used_at = now
        user.email_verified_at = now


        await session.execute(
            update(EmailVerificationToken)
            .where(
                EmailVerificationToken.user_id == user.id,
                EmailVerificationToken.used_at.is_(None),
                EmailVerificationToken.revoked_at.is_(None),
            )
            .values(revoked_at=now)
        )

        await session.commit()

    except Exception:
        await session.rollback()
        raise

    return user
