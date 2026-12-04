import jwt
from uuid import UUID
from datetime import datetime, timedelta, timezone

from relay.core.config import get_settings

def create_access_token(user_id: str | UUID) -> str:
    settings = get_settings()
    now = datetime.now(timezone.utc)

    expire = now + timedelta(
        minutes=settings.access_token_expire_minutes
    )

    payload = {
        "sub": str(user_id),
        "exp": expire,
        "iat": now,
        "type": "access"
    }

    token = jwt.encode(
        payload,
        settings.jwt_secret_key,
        algorithm=settings.jwt_algorithm
    )

    return token
