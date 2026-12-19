from uuid import UUID
from fastapi import APIRouter, Depends, status, HTTPException, Response, Cookie
from sqlalchemy.ext.asyncio import AsyncSession
from relay.services.auth import refresh_user_session

from relay.db.session import get_db_session
from relay.schemas.auth import (
    RegisterRequest,
    LoginRequest,
    UserResponse,
    AuthResponse,
    TokenResponse,
    VerifyEmailRequest,
)

from relay.services.auth import (
    refresh_user_session,
    register_user_service,
    login_user_service,
    logout_user_service
)
from relay.services.email_verification import verify_email_token
from relay.core.config import get_settings

from redis.asyncio import Redis
from relay.api.dependencies import get_current_user, get_redis
from relay.services.websocket import create_websocket_ticket
from relay.schemas.auth import WebSocketTicketResponse
from relay.models.user import User

from relay.core.rate_limiter import rate_limit

router = APIRouter(prefix="/auth", tags=["Authentication"])

@router.post(
    "/register",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
)
async def register_route(
    payload: RegisterRequest,
    session: AsyncSession = Depends(get_db_session),
    _: None = Depends(
        rate_limit(5, 3600, "register")
    ),
) -> UserResponse:
    user = await register_user_service(session, payload)
    return UserResponse.model_validate(user)

@router.post(
    "/login",
    response_model=AuthResponse,
    status_code=status.HTTP_200_OK,
)
async def login_route(
    payload: LoginRequest,
    response: Response,
    session: AsyncSession = Depends(get_db_session),
    _: None = Depends(
        rate_limit(5, 60, "login")
    ),
) -> AuthResponse:

    user, access_token, refresh_token = await login_user_service(
        session,
        payload,
    )

    settings = get_settings()

    response.set_cookie(
        key="refresh_token",
        value=refresh_token,
        httponly=True,
        secure=settings.cookie_secure,
        samesite="lax",
        max_age=settings.refresh_token_expire_days * 24 * 60 * 60,
        path="/api/auth",
    )

    return AuthResponse(
        user=UserResponse.model_validate(user),
        tokens=TokenResponse(
            access_token=access_token,
        ),
    )

@router.post(
    "/ws-ticket",
    response_model=WebSocketTicketResponse,
    status_code=status.HTTP_200_OK,
)
async def issue_websocket_ticket(
    endpoint_id: UUID,
    session: AsyncSession = Depends(get_db_session),
    redis: Redis = Depends(get_redis),
    current_user: User = Depends(get_current_user)
) -> WebSocketTicketResponse:

    ticket = await create_websocket_ticket(
        session=session,
        redis=redis,
        endpoint_id=endpoint_id,
        current_user=current_user,
    )

    return WebSocketTicketResponse(ticket=ticket)

@router.post(
    "/refresh",
    response_model=AuthResponse,
    status_code=status.HTTP_200_OK,
)
async def refresh_route(
    response: Response,
    refresh_token: str | None = Cookie(default=None),
    session: AsyncSession = Depends(get_db_session),
    _: None = Depends(
        rate_limit(10, 60, "refresh")
    ),
) -> AuthResponse:

    if not refresh_token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Refresh token missing",
        )

    user, new_access_token, new_refresh_token = await refresh_user_session(
        session,
        refresh_token
    )

    settings = get_settings()

    response.set_cookie(
        key="refresh_token",
        value=new_refresh_token,
        httponly=True,
        secure=settings.cookie_secure,
        samesite="lax",
        max_age=settings.refresh_token_expire_days * 24 * 60 * 60,
        path="/api/auth",
    )

    return AuthResponse(
        user=UserResponse.model_validate(user),
        tokens=TokenResponse(
            access_token=new_access_token,
        ),
    )

@router.post(
    "/logout",
    status_code=status.HTTP_204_NO_CONTENT,
)
async def logout_route(
    response: Response,
    refresh_token: str | None = Cookie(default=None),
    session: AsyncSession = Depends(get_db_session),
):
    if refresh_token:
        await logout_user_service(session, refresh_token)

    settings = get_settings()

    response.delete_cookie(
        key="refresh_token",
        path="/api/auth",
        httponly=True,
        secure=settings.cookie_secure,
        samesite="lax"
    )

    return None

@router.get(
    "/me",
    response_model=UserResponse,
    status_code=status.HTTP_200_OK,
)
async def get_me(
    current_user: User = Depends(get_current_user)
) -> UserResponse:

    return UserResponse.model_validate(current_user)

@router.post(
    "/verify-email",
    status_code=status.HTTP_200_OK,
)
async def verify_email_route(
    payload:  VerifyEmailRequest,
    session: AsyncSession = Depends(get_db_session),
    _: None = Depends(
        rate_limit(5, 600, "verify_email")
    ),
):
    user = await verify_email_token(session, payload.token)

    return {"message": "Email verified successfully", "email": user.email}
