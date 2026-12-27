import { SidebarProvider, SidebarInset} from "@/components/ui/sidebar"
import AppSidebar from "./AppSideBar"
import AppHeader from "./AppHeader"

export default function DashboardLayout({ children }) {
  return (
    <SidebarProvider>
      <AppSidebar />
      <SidebarInset>
        <AppHeader title="Overview" />
        <main className="p-6">
          {children} {}
        </main>
      </SidebarInset>
    </SidebarProvider>
  )
}

