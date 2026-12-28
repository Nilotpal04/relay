import { useState } from "react"

import WelcomeSection from "./components/WelcomeSection"
import EmptyEndpointsCard from "./components/EmptyEndpoints"
import GetStartedCard from "./components/GettingStarted"
import CreateEndpointModal from "../endpoints/components/CreateEndpointDialog"

export default function DashboardPage() {
  const [isModalOpen, setIsModalOpen] = useState(false)

  return (
    <div className="space-y-6">
      <WelcomeSection />
      <EmptyEndpointsCard onCreateClick={() => setIsModalOpen(true)}/>
      <GetStartedCard />

      <p className="px-1 pt-6 text-sm text-muted-foreground">
        Need help?{" "}
        <a href="/docs" className="font-medium text-foreground underline underline-offset-4 hover:text-primary">
          Read the quickstart guide
        </a>{" "}
        ·{" "}
        <a href="/api-reference" className="font-medium text-foreground underline underline-offset-4 hover:text-primary">
          Explore the API reference
        </a>
      </p>
      <CreateEndpointModal
        open={isModalOpen}
        onOpenChange={setIsModalOpen}
      />
    </div>
  )
}
