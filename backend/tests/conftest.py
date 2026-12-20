import os
from collections.abc import AsyncGenerator

import pytest_asyncio
from sqlalchemy import text
from sqlalchemy.ext.asyncio import (
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)

from relay.db.base import Base
from relay.models.user import User
from relay.models.endpoint import Endpoint
from relay.models.refresh_token import RefreshToken
from relay.models.email_verification_token import EmailVerificationToken


@pytest_asyncio.fixture(scope="session", loop_scope="session")
async def test_engine():
    database_url = os.environ.get("TEST_DATABASE_URL")

    if not database_url:
        raise RuntimeError("TEST_DATABASE_URL is not configured")

    engine = create_async_engine(database_url)

    async with engine.begin() as connection:
        await connection.run_sync(Base.metadata.create_all)

    yield engine

    async with engine.begin() as connection:
        await connection.run_sync(Base.metadata.drop_all)

    await engine.dispose()


@pytest_asyncio.fixture(loop_scope="session")
async def db_session(test_engine) -> AsyncGenerator[AsyncSession, None]:
    session_factory = async_sessionmaker(
        test_engine,
        class_=AsyncSession,
        expire_on_commit=False,
    )

    async with session_factory() as session:
        await session.execute(
            text("""
                TRUNCATE TABLE
                    email_verification_tokens,
                    refresh_tokens,
                    endpoints,
                    users
                CASCADE
            """)
        )
        await session.commit()

        yield session

        await session.rollback()
