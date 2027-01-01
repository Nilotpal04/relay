import { useState } from "react"

import EmptyDashboard from "./components/EmptyDashboard"
import OverviewPage from "./components/overview/OverviewPage"
import CreateEndpointModal from "@/features/endpoints/components/CreateEndpointDialog"

export default function DashboardPage() {
  const [isModalOpen, setIsModalOpen] = useState(false)
  const [endpoints, setEndpoints] = useState([
    { id: "preview", name: "preview", token: "preview"},
  ])

  function handleCreated(newEndpoint) {
    setEndpoints((prev) => [...prev, newEndpoint])
  }

  return (
    <>
      {endpoints.length === 0 ? (
        <EmptyDashboard
          onCreateClick={() => setIsModalOpen(true)}
        />
      ) : (
        <OverviewPage
          endpoints={endpoints}
          onCreateClick={() => setIsModalOpen(true)}
        />
      )}

      <CreateEndpointModal
        open={isModalOpen}
        onOpenChange={setIsModalOpen}
        onCreated={handleCreated}
      />
    </>
  )
}
