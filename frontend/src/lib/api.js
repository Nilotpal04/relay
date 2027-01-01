const API_BASE_URL = import.meta.env.VITE_API_BASE_URL

let getAccessToken = () => null
export function setAccessTokenGetter(fn) { getAccessToken = fn }

if (!API_BASE_URL) {
  throw new Error("VITE_API_BASE_URL is not configured.")
}

export class ApiError extends Error {
  constructor(message, status, data = null) {
    super(message)
    this.name = "ApiError"
    this.status = status
    this.data = data
  }
}

async function request(path, options = {}) {
  const {
    headers: customHeaders,
    body,
    ...config
  } = options

  const headers = new Headers(customHeaders)

  if (body !== undefined) {
    headers.set("Content-Type", "application/json")
  }

  headers.set("Accept", "application/json")

  const token = localStorage.getItem("access_token")
  if (token) {
    headers.set("Authorization", `Bearer ${token}`)
  }

  const response = await fetch(
    `${API_BASE_URL}${path}`,
    {
      ...config,
      headers,
      body: body !== undefined ? JSON.stringify(body) : undefined,
      credentials: "include",
    }
  )

  if (response.status === 204) {
    if (!response.ok) {
      throw new ApiError("Request failed", response.status)
    }

    return null
  }

  const contentType = response.headers.get("content-type")
  const data = contentType?.includes("application/json")
    ? await response.json()
    : await response.text()

  if (!response.ok) {
    const message =
      typeof data?.detail === "string"
        ? data.detail
        : typeof data?.message === "string"
          ? data.message
          : `Request failed with status ${response.status}`

    throw new ApiError(message, response.status, data)
  }

  return data
}

export const api = {
  get(path, options = {}) {
    return request(path, { ...options, method: "GET" })
  },

  post(path, body, options = {}) {
    return request(path, { ...options, method: "POST", body })
  },

  patch(path, body, options = {}) {
    return request(path, { ...options, method: "PATCH", body })
  },

  delete(path, options = {}) {
    return request(path, { ...options, method: "DELETE" })
  },
}
