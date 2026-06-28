import { formatErrorDetail } from '@/shared/formatters'

export const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://api.localhost'
export const DOCS_URL = import.meta.env.VITE_DOCS_URL || 'http://127.0.0.1:5173/'
export const APP_VERSION = __APP_VERSION__
export const IS_LOCAL_DEV = import.meta.env.DEV

async function readResponse(response) {
  const contentType = response.headers.get('content-type') || ''

  if (contentType.includes('application/json')) {
    return response.json()
  }

  return { detail: await response.text() }
}

export function createHttpClient({ onUnauthorized } = {}) {
  return async function request(path, options = {}) {
    const response = await fetch(`${API_BASE_URL}${path}`, {
      credentials: 'include',
      ...options,
    })
    const data = await readResponse(response)

    if (!response.ok) {
      const detail = formatErrorDetail(data.detail)

      if (response.status === 401 && path !== '/auth/token' && path !== '/auth/signup') {
        onUnauthorized?.(detail, {
          suppressMessage: path === '/auth/me' && detail === 'Not authenticated.',
        })
      }

      throw new Error(detail || 'Request failed')
    }

    return data
  }
}
