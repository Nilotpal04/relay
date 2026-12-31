import MetricCard from "./MetricCard"

export default function OverviewPage({ endpoints = [] }) {
  return (
    <div className="space-y-6">
      <p className="text-sm text-muted-foreground">
        Here&apos;s what&apos;s happening in your workspace.
      </p>

      <div className="grid gap-4 sm:grid-cols-3">
        <MetricCard
          label="Total endpoints"
          value="04"
          caption="endpoints created"
        />
        <MetricCard
          label="Requests captured"
          value="37"
          caption="all time"
        />
        <MetricCard
          label="Requests today"
          value="3"
          caption="since midnight"
        />
      </div>
    </div>
  )
}
