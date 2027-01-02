import { api } from "@/lib/api"

export function getDashboardStats() {
  return api.get("/api/stats")
}

export function getWorkspaceRequests({
  limit = 5,
  offset = 0,
  method,
  search,
} = {}) {
  const params = new URLSearchParams({
    limit: String(limit),
    offset: String(offset),
  })

  if (method) {
    params.set("method", method)
  }

  if (search) {
    params.set("search", search)
  }

  return api.get(`/api/requests?${params.toString()}`)
}
