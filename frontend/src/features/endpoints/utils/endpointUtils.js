const API_BASE_URL = import.meta.env.VITE_API_BASE_URL

export function getWebhookUrl(endpoint) {
  return endpoint.webhook_url || `${API_BASE_URL}/api/hooks/${endpoint.token}`
}
