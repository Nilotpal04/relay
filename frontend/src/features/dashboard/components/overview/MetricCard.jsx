import {Card, CardContent, CardHeader } from "@/components/ui/card"

export default function MetricCard({label, value, caption}) {
    return (
    <Card className="rounded-2xl border bg-card">
      <CardHeader className="px-6 pt-5 pb-2">
        <span className="text-base font-medium text-muted-foreground">
          {label}
        </span>
      </CardHeader>

      <CardContent className="flex items-baseline gap-2 px-6 pb-6 pt-0">
        <span className="text-3xl font-bold tracking-tight text-foreground">
          {value}
        </span>
        {caption && (
          <span className="text-sm text-muted-foreground">
            {caption}
          </span>
        )}
      </CardContent>
    </Card>
    )
}
