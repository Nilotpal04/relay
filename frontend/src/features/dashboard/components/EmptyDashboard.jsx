import WelcomeSection from "./WelcomeSection"
import EmptyEndpointsCard from "./EmptyEndpoints"
import GetStartedCard from "./GettingStarted"

export default function EmptyDashboard({ onCreateClick }) {
  return (
    <div className="space-y-6">
      <WelcomeSection />

      <EmptyEndpointsCard onCreateClick={onCreateClick} />

      <GetStartedCard />

      <p className="px-1 pt-6 text-sm text-muted-foreground">
        Need help?{" "}
        <a
          href="/docs"
          className="font-medium text-foreground underline underline-offset-4 hover:text-primary"
        >
          Read the quickstart guide
        </a>{" "}
        ·{" "}
        <a
          href="/api-reference"
          className="font-medium text-foreground underline underline-offset-4 hover:text-primary"
        >
          Explore the API reference
        </a>
      </p>
    </div>
  )
}
