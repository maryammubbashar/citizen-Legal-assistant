const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://127.0.0.1:8000'

async function request(path, options = {}) {
  const response = await fetch(`${API_BASE_URL}${path}`, {
    headers: { 'Content-Type': 'application/json', ...(options.headers || {}) },
    ...options,
  })

  const body = await response.json().catch(() => ({}))
  if (!response.ok) {
    throw new Error(body.detail || `Request failed (${response.status})`)
  }
  return body
}

export const getBackendHealth = () => request('/api/health')
export const getDatabaseStatus = () => request('/api/db-status')
export const saveTestMessage = (message) =>
  request('/api/test-message', {
    method: 'POST',
    body: JSON.stringify({ message }),
  })
