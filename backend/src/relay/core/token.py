import jwt
import secrets
import hashlib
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

def hash_token(token: str) -> str:
    return hashlib.sha256(token.encode()).hexdigest()

def create_opaque_token(nbytes: int = 64) -> str:
    return secrets.token_urlsafe(nbytes)

def decode_token(token: str, expected_type: str) -> dict:
    settings = get_settings()

    payload = jwt.decode(
        token,
        settings.jwt_secret_key,
        algorithms=[settings.jwt_algorithm],
        options={
            "require": ["sub", "iat", "exp", "type"]
        },
    )

    if payload.get("type") != expected_type:
        raise jwt.InvalidTokenError("Invalid token type")

    return payload
