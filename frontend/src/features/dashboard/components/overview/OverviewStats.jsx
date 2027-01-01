import MetricCard from "./MetricCard"

export default function OverviewStats({
  totalEndpoints = 0,
  totalRequests = 0,
  requestsToday = 0,
}) {
  const metrics = [
    {
      id: "total-endpoints",
      label: "Total endpoints",
      value: String(totalEndpoints).padStart(2, "0"),
      caption: "endpoints created",
    },
    {
      id: "requests-captured",
      label: "Requests captured",
      value: String(totalRequests),
      caption: "all time",
    },
    {
      id: "requests-today",
      label: "Requests today",
      value: String(requestsToday),
      caption: "since midnight",
    },
  ]

  return (
    <div className="grid grid-cols-1 gap-4 sm:grid-cols-3">
      {metrics.map((metric) => (
        <MetricCard
          key={metric.id}
          label={metric.label}
          value={metric.value}
          caption={metric.caption}
        />
      ))}
    </div>
  )
}
