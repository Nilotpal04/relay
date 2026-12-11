from datetime import datetime, timedelta, timezone

from sqlalchemy import update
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
