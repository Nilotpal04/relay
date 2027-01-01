import OverviewStats from "./OverviewStats"

export default function OverviewPage() {
  const stats = {
    totalEndpoints: 4,
    totalRequests: 37,
    requestsToday: 3,
  }

  return (
    <div className="space-y-6">
      <OverviewStats
        totalEndpoints={stats.totalEndpoints}
        totalRequests={stats.totalRequests}
        requestsToday={stats.requestsToday}
      />

    </div>
  )
}
