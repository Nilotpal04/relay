from pydantic import BaseModel

class DashboardStatsResponse(BaseModel):
    total_endpoints: int
    total_requests: int
    requests_today: int
