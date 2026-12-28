import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"

const steps = [
  {
    number: 1,
    title: "Create an endpoint",
    description: "Generate a unique URL.",
  },
  {
    number: 2,
    title: "Send a webhook",
    description: "Use a test request or service.",
  },
  {
    number: 3,
    title: "Inspect the request",
    description: "Explore headers and payload.",
  },
]

export default function GetStartedCard() {
  return (
    <Card className="w-full rounded-2xl">
      <CardHeader className="px-8 pt-3 pb-3">
        <CardTitle className="text-xl font-semibold tracking-tight">
          Get started
        </CardTitle>
      </CardHeader>

      <CardContent className="space-y-5 px-8 pb-8">
        {steps.map((step) => (
          <div key={step.number} className="flex items-start gap-4">
            <div className="flex h-9 w-9 shrink-0 items-center justify-center rounded-full border-2 border-muted-foreground/30 bg-muted/40 text-sm font-semibold text-muted-foreground">
              {step.number}
            </div>

            <div className="space-y-0.5">
              <h4 className="text-base font-semibold leading-tight text-foreground">
                {step.title}
              </h4>
              <p className="text-sm text-muted-foreground">
                {step.description}
              </p>
            </div>
          </div>
        ))}
      </CardContent>
    </Card>
  )
}
