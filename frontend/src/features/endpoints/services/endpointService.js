import { api } from "@/lib/api"

export function createEndpoint(name) {
  return api.post("/api/endpoints", { name })
}
