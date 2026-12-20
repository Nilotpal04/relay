from datetime import datetime, timedelta, timezone
from unittest.mock import AsyncMock

import pytest
from fastapi import HTTPException
from sqlalchemy import select

from relay.models.user import User
from relay.models.refresh_token import RefreshToken
from relay.schemas.auth import RegisterRequest, LoginRequest
from relay.core.security import hash_password
from relay.core.token import hash_token
from relay.services import auth as auth_service

pytestmark = pytest.mark.asyncio(loop_scope="session")

@pytest.fixture(autouse=True)
def mock_email_delivery(monkeypatch):
    monkeypatch.setattr(
        auth_service,
        "create_email_verification_token",
        AsyncMock(return_value="test-verification-token"),
    )
    monkeypatch.setattr(
        auth_service,
        "send_verification_email",
        AsyncMock(),
    )


@pytest.fixture(autouse=True)
def test_settings(monkeypatch):
    settings = auth_service.get_settings().model_copy(
        update={"refresh_token_expire_days": 7}
    )
    monkeypatch.setattr(auth_service, "get_settings", lambda: settings)


async def create_user(session, **overrides):
    data = {
        "name": "Test User",
        "username": "testuser",
        "email": "test@example.com",
        "hashed_password": hash_password("correct-password"),
        "is_active": True,
    }
    data.update(overrides)

    user = User(**data)
    session.add(user)
    await session.commit()
    await session.refresh(user)

    return user


async def create_refresh_token(session, user, token, **overrides):
    data = {
        "user_id": user.id,
        "token_hash": hash_token(token),
        "expires_at": datetime.now(timezone.utc) + timedelta(days=7),
    }
    data.update(overrides)

    record = RefreshToken(**data)
    session.add(record)
    await session.commit()
    await session.refresh(record)

    return record


# Registration

@pytest.mark.asyncio
async def test_register_user_successfully(db_session):
    payload = RegisterRequest(
        name="Alice",
        username="alice",
        email="ALICE@example.com",
        password="secure-password",
    )

    user = await auth_service.register_user_service(db_session, payload)

    assert user.id is not None
    assert user.email == "alice@example.com"
    assert user.username == "alice"
    assert user.hashed_password != payload.password


@pytest.mark.asyncio
async def test_register_rejects_duplicate_email(db_session):
    await create_user(db_session)

    payload = RegisterRequest(
        name="Another User",
        username="another",
        email="TEST@example.com",
        password="secure-password",
    )

    with pytest.raises(HTTPException) as exc:
        await auth_service.register_user_service(db_session, payload)

    assert exc.value.status_code == 409


@pytest.mark.asyncio
async def test_register_rejects_duplicate_username(db_session):
    await create_user(db_session)

    payload = RegisterRequest(
        name="Another User",
        username="TESTUSER",
        email="another@example.com",
        password="secure-password",
    )

    with pytest.raises(HTTPException) as exc:
        await auth_service.register_user_service(db_session, payload)

    assert exc.value.status_code == 409


# Login

@pytest.mark.asyncio
async def test_login_with_email(db_session):
    user = await create_user(db_session)

    payload = LoginRequest(
        identifier=user.email,
        password="correct-password",
    )

    logged_in_user, access_token, refresh_token = (
        await auth_service.login_user_service(db_session, payload)
    )

    assert logged_in_user.id == user.id
    assert access_token
    assert refresh_token


@pytest.mark.asyncio
async def test_login_with_username(db_session):
    user = await create_user(db_session)

    payload = LoginRequest(
        identifier=user.username,
        password="correct-password",
    )

    logged_in_user, _, _ = await auth_service.login_user_service(
        db_session, payload
    )

    assert logged_in_user.id == user.id


@pytest.mark.asyncio
async def test_login_rejects_wrong_password(db_session):
    await create_user(db_session)

    payload = LoginRequest(
        identifier="test@example.com",
        password="wrong-password",
    )

    with pytest.raises(HTTPException) as exc:
        await auth_service.login_user_service(db_session, payload)

    assert exc.value.status_code == 401


@pytest.mark.asyncio
async def test_login_rejects_inactive_user(db_session):
    user = await create_user(db_session, is_active=False)

    payload = LoginRequest(
        identifier=user.email,
        password="correct-password",
    )

    with pytest.raises(HTTPException) as exc:
        await auth_service.login_user_service(db_session, payload)

    assert exc.value.status_code == 403


# Refresh token lifecycle

@pytest.mark.asyncio
async def test_refresh_rotates_token(db_session):
    user = await create_user(db_session)
    old_token = "old-refresh-token"

    old_record = await create_refresh_token(db_session, user, old_token)

    refreshed_user, access_token, new_refresh_token = (
        await auth_service.refresh_user_session(db_session, old_token)
    )

    await db_session.refresh(old_record)

    assert refreshed_user.id == user.id
    assert access_token
    assert new_refresh_token != old_token
    assert old_record.revoked_at is not None

    result = await db_session.execute(
        select(RefreshToken).where(
            RefreshToken.token_hash == hash_token(new_refresh_token)
        )
    )
    assert result.scalar_one_or_none() is not None


@pytest.mark.asyncio
async def test_refresh_rejects_unknown_token(db_session):
    with pytest.raises(HTTPException) as exc:
        await auth_service.refresh_user_session(
            db_session, "unknown-token"
        )

    assert exc.value.status_code == 401


@pytest.mark.asyncio
async def test_refresh_rejects_expired_token(db_session):
    user = await create_user(db_session)

    token = "expired-refresh-token"
    record = await create_refresh_token(
        db_session,
        user,
        token,
        expires_at=datetime.now(timezone.utc) - timedelta(days=1),
    )

    with pytest.raises(HTTPException) as exc:
        await auth_service.refresh_user_session(db_session, token)

    await db_session.refresh(record)

    assert exc.value.status_code == 401
    assert record.revoked_at is not None


@pytest.mark.asyncio
async def test_refresh_reuse_revokes_all_active_sessions(db_session):
    user = await create_user(db_session)

    reused_token = "previously-revoked-token"
    active_token = "another-active-token"

    reused_record = await create_refresh_token(
        db_session,
        user,
        reused_token,
        revoked_at=datetime.now(timezone.utc),
    )
    active_record = await create_refresh_token(
        db_session, user, active_token
    )

    with pytest.raises(HTTPException) as exc:
        await auth_service.refresh_user_session(db_session, reused_token)

    await db_session.refresh(active_record)

    assert exc.value.status_code == 401
    assert "reuse detected" in exc.value.detail.lower()
    assert active_record.revoked_at is not None


# Logout

@pytest.mark.asyncio
async def test_logout_revokes_refresh_token(db_session):
    user = await create_user(db_session)
    token = "logout-refresh-token"

    record = await create_refresh_token(db_session, user, token)

    await auth_service.logout_user_service(db_session, token)
    await db_session.refresh(record)

    assert record.revoked_at is not None


@pytest.mark.asyncio
async def test_logout_handles_unknown_token(db_session):
    # Unknown tokens should not cause logout to fail.
    await auth_service.logout_user_service(
        db_session, "unknown-refresh-token"
    )
