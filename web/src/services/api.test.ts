import { afterEach, describe, expect, it, vi } from 'vitest'
import { apiRequest } from './api'

function mockFetchOnce(response: Response | Error) {
  const fetchMock = vi.fn(() =>
    response instanceof Error ? Promise.reject(response) : Promise.resolve(response),
  )
  vi.stubGlobal('fetch', fetchMock)
  return fetchMock
}

function json(body: unknown, status: number): Response {
  return new Response(JSON.stringify(body), {
    status,
    headers: { 'Content-Type': 'application/json' },
  })
}

afterEach(() => {
  vi.unstubAllGlobals()
})

describe('apiRequest', () => {
  it('returns the parsed JSON body on success', async () => {
    mockFetchOnce(json({ status: 'ok' }, 200))

    await expect(apiRequest('/health', {})).resolves.toEqual({ status: 'ok' })
  })

  it('calls the configured API base URL', async () => {
    const fetchMock = mockFetchOnce(json({}, 200))

    await apiRequest('/chat', { method: 'POST' })

    expect(fetchMock).toHaveBeenCalledWith('http://api.test/chat', { method: 'POST' })
  })

  it('shows a friendly message when the API is unreachable', async () => {
    mockFetchOnce(new TypeError('Failed to fetch'))

    await expect(apiRequest('/chat', {})).rejects.toThrow(
      'Cannot reach the server. Is the API running?',
    )
  })

  it('uses a string detail as the error message', async () => {
    mockFetchOnce(json({ detail: 'The language model is not configured.' }, 503))

    await expect(apiRequest('/chat', {})).rejects.toThrow('The language model is not configured.')
  })

  it('uses the first message of a validation-error detail list', async () => {
    mockFetchOnce(json({ detail: [{ msg: 'Value error, question must not be empty' }] }, 422))

    await expect(apiRequest('/chat', {})).rejects.toThrow(
      'Value error, question must not be empty',
    )
  })

  it('falls back to the status code when the error body is not JSON', async () => {
    mockFetchOnce(new Response('<html>Bad gateway</html>', { status: 502 }))

    await expect(apiRequest('/chat', {})).rejects.toThrow('Request failed (502)')
  })
})
