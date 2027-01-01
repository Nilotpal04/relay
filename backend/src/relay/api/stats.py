from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from relay.db.session import get_db_session
from relay.api.dependencies import get_current_user
from relay.models.user import User
from relay.schemas.stats import DashboardStatsResponse
from relay.services.stats import get_workspace_stats

router = APIRouter(tags=["Stats"])

@router.get("/stats", response_model=DashboardStatsResponse)
async def get_stats_route(
    session: AsyncSession = Depends(get_db_session),
    current_user: User = Depends(get_current_user),
) -> DashboardStatsResponse:
    stats = await get_workspace_stats(session, current_user)
    return DashboardStatsResponse(**stats)
