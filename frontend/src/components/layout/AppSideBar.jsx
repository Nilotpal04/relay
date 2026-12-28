import {
  Sidebar,
  SidebarHeader,
  SidebarContent,
  SidebarGroup,
  SidebarGroupLabel,
  SidebarMenu,
  SidebarMenuItem,
  SidebarMenuButton,
  SidebarFooter,
  SidebarSeparator,
} from "@/components/ui/sidebar"

import {
  LayoutDashboard,
  Webhook,
  Activity,
  BookOpen,
  Code2,
  Settings,
} from "lucide-react"

const workspaceItems = [
  { title: "Overview", url: "/overview", icon: LayoutDashboard },
  { title: "Endpoints", url: "/endpoints", icon: Webhook },
  { title: "Activity", url: "/activity", icon: Activity },
]

const resourceItems = [
  { title: "Documentation", url: "/docs", icon: BookOpen },
  { title: "API Reference", url: "/api-reference", icon: Code2 },
]

function AppSidebar() {
  return (
    <Sidebar className="w-64">
      <SidebarHeader className="px-4 pt-5 pb-2">
        <div className="flex items-center gap-3">
          <div className="flex h-9 w-9 items-center justify-center rounded-lg border bg-background shadow-sm">
            <Activity className="h-5 w-5" />
          </div>
          <span className="text-3xl font-bold tracking-tight">Relay</span>
        </div>
      </SidebarHeader>

      <SidebarContent className="space-y-6 px-3 pt-4">
        <SidebarGroup className="p-0">
          <SidebarGroupLabel className="mb-2 px-2 text-xs font-semibold uppercase tracking-wider text-muted-foreground">
            Workspace
          </SidebarGroupLabel>
          <SidebarMenu className="space-y-1">
            {workspaceItems.map((item) => (
              <SidebarMenuItem key={item.title}>
                <SidebarMenuButton
                  asChild
                  className="h-10 px-2 text-[15px] font-medium"
                >
                  <a href={item.url} className="flex items-center gap-3">
                    <item.icon className="h-5 w-5" />
                    <span>{item.title}</span>
                  </a>
                </SidebarMenuButton>
              </SidebarMenuItem>
            ))}
          </SidebarMenu>
        </SidebarGroup>

        <SidebarGroup className="p-0">
          <SidebarGroupLabel className="mb-2 px-2 text-xs font-semibold uppercase tracking-wider text-muted-foreground">
            Resources
          </SidebarGroupLabel>
          <SidebarMenu className="space-y-1">
            {resourceItems.map((item) => (
              <SidebarMenuItem key={item.title}>
                <SidebarMenuButton
                  asChild
                  className="h-10 px-2 text-[15px] font-medium"
                >
                  <a href={item.url} className="flex items-center gap-3">
                    <item.icon className="h-5 w-5" />
                    <span>{item.title}</span>
                  </a>
                </SidebarMenuButton>
              </SidebarMenuItem>
            ))}
          </SidebarMenu>
        </SidebarGroup>
      </SidebarContent>

      <SidebarFooter className="px-3 pb-4">
        <SidebarMenu className="space-y-1">
          <SidebarMenuItem>
            <SidebarMenuButton
              asChild
              className="h-10 px-2 text-[15px] font-medium"
            >
              <a href="/settings" className="flex items-center gap-3">
                <Settings className="h-5 w-5" />
                <span>Settings</span>
              </a>
            </SidebarMenuButton>
          </SidebarMenuItem>
        </SidebarMenu>
    <SidebarSeparator/>
        <div className="mt-2 flex items-center gap-3 rounded-lg px-2">
          <div className="flex h-10 w-10 shrink-0 items-center justify-center rounded-full bg-muted text-sm font-semibold">
            N
          </div>
          <div className="flex min-w-0 flex-col">
            <span className="truncate text-sm font-medium">Your account</span>
            <span className="truncate text-xs text-muted-foreground">
              name@example.com
            </span>
          </div>
        </div>
      </SidebarFooter>
    </Sidebar>
  )
}

export default AppSidebar
