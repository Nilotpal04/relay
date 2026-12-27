import AppLayout from "@/components/layout/AppLayout"
import DashboardPage from "@/features/dashboard/DashboardPage"

function App() {
  return (
    <AppLayout title="Overview">
      <DashboardPage />
    </AppLayout>
  )
}

export default App
